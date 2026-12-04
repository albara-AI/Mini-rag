from motor.motor_asyncio import AsyncIOMotorDatabase

from .base_data_model import base_data_model
from .db_schemes.assite import Asset
from .enums.data_base_enums import data_base_enums
from bson.objectid import ObjectId

class assets_model(base_data_model):

    def __init__(self, db_client: AsyncIOMotorDatabase):
        super().__init__(db_client=db_client)
        self.collection = self.db_client[data_base_enums.COLLECTION_ASSET_NAME.value]
        
    @classmethod    
    async def create_instance(cls, db_client: AsyncIOMotorDatabase):
        instance = cls(db_client)
        await instance.init_collection()
        return instance
        

    async def init_collection(self,):
        all_collection = await self.db_client.list_collection_names()
        if data_base_enums.COLLECTION_ASSET_NAME.value not in all_collection:
            self.collection = self.db_client[data_base_enums.COLLECTION_ASSET_NAME.value]
            indexes = Asset.get_index()
            for index in indexes:
                await self.collection.create_index(
                    index["key"],
                    name = index["name"],
                    unique = index["unique"]
                )
                
    async def create_project(self, asset: Asset):
        result = await self.collection.insert_one(
            asset.model_dump(by_alias=True, exclude_none=True)  ## same project.dict()
        )
        asset.id = result.inserted_id
        return asset
    
    
    async def get_all_project_assets(self, asset_project_id: str | ObjectId):
            return await self.collection.find(
                {
                    "asset_project_id": (
                        ObjectId(asset_project_id)
                        if isinstance(asset_project_id, str)
                        else asset_project_id
                    )
                }
            ).to_list(length=None)
        
            