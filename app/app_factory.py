from fastapi import FastAPI
from motor.motor_asyncio import AsyncIOMotorClient

from app.helpers.config import get_settings
from app.routers import base_routers, data_routers


def create_app():
    app = FastAPI()

    @app.on_event("startup")
    async def startup_db_client():
        settings = get_settings()
        app.mongo_conn = AsyncIOMotorClient(settings.MONGODB_URL)  # type: ignore
        app.db_client = app.mongo_conn[settings.MONGODB_DATABASE]# type: ignore

    @app.on_event("shutdown")
    async def shutdown_db_client():
        app.mongo_conn.close()      # type: ignore

    app.include_router(base_routers.base_router)
    app.include_router(data_routers.data_router)
    return app