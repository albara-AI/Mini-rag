"""Asset repository: CRUD for the assets collection (uploaded files)."""
from motor.motor_asyncio import AsyncIOMotorDatabase

from .base_data_model import base_data_model
from .db_schemes.assite import Asset
from .enums.data_base_enums import data_base_enums

class assets_model(base_data_model):
    """
    Purpose: Data access for assets (collection "assets").
    """
    def __init__(self, db_client: AsyncIOMotorDatabase) -> None:
        """
        Purpose: Bind the assets collection.
        Args:
            db_client: Mongo database handle.
        """
        super().__init__(db_client=db_client)
        self.collection = self.db_client[data_base_enums.COLLECTION_ASSET_NAME.value]
        
    @classmethod    
    async def create_instance(cls, db_client: AsyncIOMotorDatabase) -> "assets_model":
        """
        Purpose: Async factory - build the model and make sure its collection and indexes exist.
        Args:
            db_client: Mongo database handle.
        Returns:
            Ready-to-use model instance.
        """
        instance = cls(db_client)
        await instance.init_collection()
        return instance
        

    async def init_collection(self) -> None:
        """
        Purpose: Create the collection's indexes the first time the collection is seen.
        Returns:
            None. Existing collections are left untouched.
        """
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
                
    async def create_project(self, asset: Asset) -> Asset:
        """
        Purpose: Insert an asset document (name kept for now, see TD-001: it creates an asset).
        Args:
            asset: asset to store (id is ignored).
        Returns:
            The same asset with its new Mongo id set.
        Raises:
            pymongo.errors.DuplicateKeyError: if the project already has an asset with this name.
        """
        result = await self.collection.insert_one(
            # exclude_none drops the empty _id and optional fields so Mongo generates the id.
            asset.model_dump(by_alias=True, exclude_none=True)
        )
        asset.id = result.inserted_id
        return asset
