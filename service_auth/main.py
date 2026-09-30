from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import event

from service_auth.api.routes.auth_sessions import router as auth_sessions_router
from service_auth.api.routes.sessions import router as user_sessions_router
from service_auth.api.routes.users import router as users_router
from service_auth.api.routes.identity_providers import (
    router as identity_providers_router,
)

from service_auth.db.database import engine

from service_auth.models.base import Base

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


app = FastAPI(lifespan=lifespan)
app.include_router(auth_sessions_router)
app.include_router(identity_providers_router)
app.include_router(user_sessions_router)
app.include_router(users_router)
