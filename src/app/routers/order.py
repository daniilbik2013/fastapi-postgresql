from fastapi import Request, Depends, HTTPException, APIRouter
from src.app.configs.limiter import limiter
from fastapi.templating import Jinja2Templates
from src.app.dependencies import get_order_repo
from src.db import OrderRepository
from src.app.models import UpdateStatus

router = APIRouter()
templates = Jinja2Templates(directory="/src/app/templates")

@router.delete('/delete_order/{order_id}')
@limiter.limit("10/minute")
async def order_delete(request: Request, order_id: int, order_repo: OrderRepository = Depends(get_order_repo)):
        delete = await order_repo.delete(order_id)
        if delete is False:
            raise HTTPException(status_code=500, detail="Не удалось узнать о заказе")
        elif isinstance(delete, OrderNotFound):
            raise HTTPException(status_code=404, detail="Такого заказа не нашлось")
        return {'status': 'ok'}

@router.get('/order/limit/{limit}')
@limiter.limit("30/minute")
async def order_limit(request: Request, limit: int, order_repo: OrderRepository = Depends(get_order_repo)):
        if limit not in [5, 10, 20, 45]:
                raise HTTPException(status_code=404, detail='Невозможный лимит')
        orders = await my_repo.get_all_limit(limit)
        if orders is False:
            raise HTTPException(status_code=500, detail="Не удалось достать заказы из базы")
        return templates.TemplateResponse(
            "order.html",
            context={"request": request, "orders": orders}
        )

@router.patch('/update_order/{order_id}')
@limiter.limit("10/minute")
async def update(request: Request, order_id: int, data: UpdateStatus, order_repo: OrderRepository = Depends(get_order_repo)):
        update = await order_repo.update_status(order_id, data.status)
        if isinstance(update, OrderNotFound):
            raise HTTPException(status_code=404, detail="Такого заказа не нашлось")
        elif update is False:
            raise HTTPException(status_code=500, detail="Не удалось обновить заказ")
        return {'status': 'ok'}