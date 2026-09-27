from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import event

from api.auth_service.routes.auth_identities import (
    router as auth_identities_router,
)
from api.auth_service.routes.user_identities import (
    router as user_identities_router,
)
from api.auth_service.routes.users import (
    router as users_router
)
from api.auth_service.routes.identity_providers import (
    router as identity_providers_router,
)

from db.database import engine

from models.auth.base import Base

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
app.include_router(auth_identities_router)
app.include_router(identity_providers_router)
app.include_router(user_identities_router)
app.include_router(users_router)
