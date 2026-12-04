"""Characterization tests for assets_model."""
import pytest
from bson.objectid import ObjectId
from pymongo.errors import DuplicateKeyError

from app.models.assets_model import assets_model
from app.models.db_schemes.assite import Asset


def build_asset(project_id: ObjectId, name: str = "abc_a.txt") -> Asset:
    """
    Purpose: Build a file asset for a project.
    Args:
        project_id: owning project ObjectId.
        name: asset name.
    Returns:
        Asset instance (not stored).
    """
    return Asset(asset_project_id=project_id, asset_type="file", asset_name=name, asset_size=5)


async def test_init_collection_creates_asset_indexes(mongo_db) -> None:
    """
    Purpose: A new assets collection gets both indexes with the right uniqueness.
    Args:
        mongo_db: in-memory database.
    """
    await assets_model.create_instance(db_client=mongo_db)

    indexes = await mongo_db["assets"].index_information()

    assert indexes["asset_project_id_index_1"]["key"] == [("asset_project_id", 1)]
    assert not indexes["asset_project_id_index_1"].get("unique", False)
    assert indexes["asset_project_id_name_index_1"]["key"] == [("asset_project_id", 1), ("asset_name", 1)]
    assert indexes["asset_project_id_name_index_1"]["unique"] is True


async def test_create_project_stores_asset_and_sets_id(mongo_db) -> None:
    """
    Purpose: assets_model.create_project (misnamed) inserts the asset and sets its id.
    Args:
        mongo_db: in-memory database.
    """
    model = await assets_model.create_instance(db_client=mongo_db)
    project_id = ObjectId()

    asset = await model.create_project(asset=build_asset(project_id))

    stored = await mongo_db["assets"].find_one({"_id": asset.id})
    assert stored["asset_name"] == "abc_a.txt"
    assert stored["asset_size"] == 5
    assert stored["asset_project_id"] == project_id
    assert "asset_config" not in stored  # exclude_none drops empty fields
    assert stored["asset_pushed_at"] is not None


async def test_create_project_duplicate_name_in_same_project_raises(mongo_db) -> None:
    """
    Purpose: Error case - the unique (project, name) index rejects duplicates.
    Args:
        mongo_db: in-memory database.
    """
    model = await assets_model.create_instance(db_client=mongo_db)
    project_id = ObjectId()
    await model.create_project(asset=build_asset(project_id))

    with pytest.raises(DuplicateKeyError):
        await model.create_project(asset=build_asset(project_id))
