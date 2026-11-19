from motor.motor_asyncio import AsyncIOMotorDatabase

from .base_data_model import base_data_model
from .db_schemes.project import Project
from .enums.data_base_enums import data_base_enums


class project_model(base_data_model):

    def __init__(self, db_client: AsyncIOMotorDatabase):
        super().__init__(db_client=db_client)
        self.collection = self.db_client[data_base_enums.COLLECTION_PROJECT_NAME.value]
        
    async def create_project(self, project: Project):
        result = await self.collection.insert_one(
            project.model_dump(by_alias=True, exclude_none=True)  ## same project.dict()
        )
        project.id = result.inserted_id
        return project