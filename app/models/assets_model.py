"""Asset repository: CRUD for the assets collection (uploaded files)."""
from .base_data_model import base_data_model
from .db_schemes.assite import Asset
from .enums.data_base_enums import data_base_enums

class assets_model(base_data_model):
    """
    Purpose: Data access for assets (collection "assets").
    """
    collection_name = data_base_enums.COLLECTION_ASSET_NAME.value
    schema_class = Asset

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
