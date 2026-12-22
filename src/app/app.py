from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from contextlib import asynccontextmanager
from src.db.core.db_config import engine, async_session
from src.db.models import Base
from src.app.routers import pages, order
from src.app.configs import limiter

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    app.state.session_maker = async_session
    try:
        yield
    finally:
        await engine.dispose()

app = FastAPI(lifespan=lifespan)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.mount("/static", StaticFiles(directory="src/app/static"), name="static")
app.mount("/icons", StaticFiles(directory="src/app/icons"), name="icons")

app.include_router(pages.router)
app.include_router(order.router)