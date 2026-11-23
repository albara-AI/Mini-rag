from app.helpers.config import get_settings, Settings
from motor.motor_asyncio import AsyncIOMotorDatabase


class base_data_model:
    def __init__(self, db_client: AsyncIOMotorDatabase):
        self.db_client = db_client
        self.app_settings = get_settings()
