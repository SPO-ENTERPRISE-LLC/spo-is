from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import event

from app.api.routes.auth_sessions import router as auth_sessions_router
from app.api.routes.users import router as users_router
from app.api.routes.session_providers import (
    router as session_providers_router,
)

from app.db.database import engine

from app.models import Base


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
        yield
    finally:
        await engine.dispose()



app_auth = FastAPI(lifespan=lifespan)
app_auth.include_router(auth_sessions_router)
app_auth.include_router(session_providers_router)
app_auth.include_router(users_router)
