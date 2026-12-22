from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from src.main_configs.logger import logger
from src.db.models import Order
from src.app.exceptions import OrderNotFound

class OrderRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all_orders(self):
        try:
            orders = await self.db.execute(select(Order))
            return orders.scalars().all()
        except Exception as e:
            logger.error(f"Ошибка в get_all_orders: {e}")
            return False

    async def get_by_id(self, order_id: int):
        try:
            order = await self.db.get(Order, order_id)
            if not order:
                return OrderNotFound()
            return order
        except Exception as e:
            logger.error(f"Ошибка в get_by_id(order): {e}")
            return False

    async def get_all_limit(self, limit: int):
        try:
            orders = await self.db.execute(select(Order).limit(limit))
            return orders.scalars().all()
        except Exception as e:
            logger.error(f"Ошибка в get_all_limit: {e}")
            return False
    
    async def create_order(self, name: str, number: str, username: str, title: str, description: str):
        new_order = Order(
            owner=name,
            username=username,
            number=number,
            title=title,
            description=description
        )
        self.db.add(new_order)
        try:
            await self.db.commit()
            return True
        except Exception as e:
            await self.db.rollback()
            logger.critical(f"Не удалось добавить заказ, ошибка: {e}")
            return False

    async def delete_order(self, order_id: int):
        order = await self.db.get(Order, order_id)
        if not order:
            return OrderNotFound()
        self.db.delete(order)
        try:
            await self.db.commit()
            return True
        except Exception as e:
            self.db.rollback()
            logger.critical(f"Ошибка в delete_order: {e}")
            return False

    async def update_status(self, order_id: int, new_status: str):
        order = await self.db.get(Order, order_id)
        if not order:
            return OrderNotFound()
        try:
            order.status = new_status
            await self.db.commit()
            return True
        except Exception as e:
            await self.db.rollback()
            logger.critical(f"Ошибка в update_status: {e}")
            return False