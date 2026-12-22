from fastapi import Depends, Request, APIRouter, HTTPException
from fastapi.templating import Jinja2Templates
from src.app.configs.limiter import limiter
from src.app.dependencies import get_order_repo
from src.app.exceptions import OrderNotFound
from src.db import OrderRepository

router = APIRouter()
templates = Jinja2Templates(directory="src/app/templates")

@router.get('/', include_in_schema=False)
@limiter.limit("30/minute")
async def index_page(request: Request, order_repo: OrderRepository = Depends(get_order_repo)):
    orders = await order_repo.get_all_limit(5)
    if orders is False:
        raise HTTPException(status_code=500, detail="Не удалось получить данные о заказах")
    return templates.TemplateResponse(
        "index.html",
        context={"request": request, "orders": orders}
    )

@router.get('/ui/orders', include_in_schema=False)
@limiter.limit("30/minute")
async def orders_page(request: Request, order_repo: OrderRepository = Depends(get_order_repo)):
    
    orders = await order_repo.get_all_orders()
    if isinstance(orders, OrderNotFound):
        raise HTTPException(status_code=404, detail="Заказ не найден")
    elif orders is False:
        raise HTTPException(status_code=500, detail="Не удалось узнать о всех заказах")
    return templates.TemplateResponse(
        "order.html",
        context={
            "request": request,
            "order_data": orders
        }
    )

@router.get('/ui/order/{order_id}', include_in_schema=False)
@limiter.limit("30/minute")
async def order_page(request: Request, order_id: int, order_repo: OrderRepository = Depends(get_order_repo)):
    order = await order_repo.get_by_id(order_id)
    if order is False:
        raise HTTPException(status_code=500, detail="Не удалось получить данные о заказе")
    elif isinstance(order, OrderNotFound):
        raise HTTPException(status_code=404, detail="Не нашли данный заказ")
    return templates.TemplateResponse(
        "settingOrders.html",
        context={"request": request, "order": order}        
    )