from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import event

from app.api.routes.auth_sessions import router as auth_sessions_router
from app.api.routes.sessions import router as user_sessions_router
from app.api.routes.users import router as users_router
from app.api.routes.session_providers import (
    router as identity_providers_router,
)

from app.db.database import engine

from app.models import Base

# TEMP
if engine.sync_engine.dialect.name == "sqlite":
    @event.listens_for(engine.sync_engine, "connect")
    def enable_sqlite_foreign_keys(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys = ON")
        cursor.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
        yield
    finally:
        await engine.dispose()

# uv run --package auth-service uvicorn main:app_auth --app-dir services/auth --reload

app_auth = FastAPI(lifespan=lifespan)
app_auth.include_router(auth_sessions_router)
app_auth.include_router(identity_providers_router)
app_auth.include_router(user_sessions_router)
app_auth.include_router(users_router)
