from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession
from src.db import OrderRepository

async def get_order_repo(request: Request):
    session_maker = request.app.state.session_maker
    async with session_maker() as session:
        order_repo = OrderRepository(session)
        yield order_repo

async def get_db(request: Request):
    session_maker = request.app.state.session_maker
    async with session_maker() as session:
        yield session