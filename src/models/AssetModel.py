"""Asset repository: CRUD for the assets collection (uploaded files)."""
from bson.objectid import ObjectId

from .BaseDataModel import BaseDataModel
from .db_schemes.asset import Asset
from .enums.DataBaseEnum import DataBaseEnum

class AssetModel(BaseDataModel):
    """
    Purpose: Data access for assets (collection "assets").
    """
    collection_name = DataBaseEnum.COLLECTION_ASSET_NAME.value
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

    async def get_all_project_assets(self, asset_project_id: ObjectId, asset_type: str) -> list[Asset]:
        """
        Purpose: List every asset of one type (e.g. "file") that belongs to a project.
        Args:
            asset_project_id: Mongo id of the project.
            asset_type: AssetTypeEnum value to keep.
        Returns:
            The matching assets; an empty list when there are none.
        """
        records = await self.collection.find({
            "asset_project_id": asset_project_id,
            "asset_type": asset_type,
        }).to_list(length=None)
        return [Asset(**record) for record in records]

    async def get_asset_record(self, asset_project_id: ObjectId, asset_name: str) -> Asset | None:
        """
        Purpose: Find one asset of a project by its stored name (the file_id returned by upload).
        Args:
            asset_project_id: Mongo id of the project.
            asset_name: stored file name.
        Returns:
            The asset, or None when the project has no asset with that name.
        """
        record = await self.collection.find_one({
            "asset_project_id": asset_project_id,
            "asset_name": asset_name,
        })
        return Asset(**record) if record else None
