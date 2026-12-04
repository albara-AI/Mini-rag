"""Characterization tests for the pydantic DB schemas."""
import pytest
from bson.objectid import ObjectId
from pydantic import ValidationError

from app.models.db_schemes.assite import Asset
from app.models.db_schemes.data_chunk import DataChunk
from app.models.db_schemes.project import Project


def test_project_rejects_empty_and_non_alnum_ids() -> None:
    """
    Purpose: project_id must be non-empty and alphanumeric.
    """
    with pytest.raises(ValidationError):
        Project(project_id="")
    with pytest.raises(ValidationError):
        Project(project_id="a b")


def test_project_dump_uses_mongo_id_alias() -> None:
    """
    Purpose: Dumping by alias with exclude_none omits a missing _id.
    """
    assert Project(project_id="abc").model_dump(by_alias=True, exclude_none=True) == {"project_id": "abc"}


def test_data_chunk_order_must_be_positive() -> None:
    """
    Purpose: Error case - chunk_order 0 is rejected.
    """
    with pytest.raises(ValidationError):
        DataChunk(chunk_text="x", chunk_metadata={}, chunk_order=0, chunk_project_id=ObjectId())


def test_data_chunk_rejects_empty_text() -> None:
    """
    Purpose: Error case - empty chunk text is rejected.
    """
    with pytest.raises(ValidationError):
        DataChunk(chunk_text="", chunk_metadata={}, chunk_order=1, chunk_project_id=ObjectId())


def test_asset_defaults_pushed_at_and_rejects_negative_size() -> None:
    """
    Purpose: asset_pushed_at is set automatically; a negative size is rejected.
    """
    asset = Asset(asset_project_id=ObjectId(), asset_type="file", asset_name="a")

    assert asset.asset_pushed_at is not None
    with pytest.raises(ValidationError):
        Asset(asset_project_id=ObjectId(), asset_type="file", asset_name="a", asset_size=-1)


def test_index_definitions_are_stable() -> None:
    """
    Purpose: Index names stay the same (renaming them would create duplicate indexes in Mongo).
    """
    assert [index["name"] for index in Project.get_index()] == ["project_id_index_1"]
    assert [index["name"] for index in DataChunk.get_index()] == ["chunk_project_id_index_1"]
    assert [index["name"] for index in Asset.get_index()] == [
        "asset_project_id_index_1",
        "asset_project_id_name_index_1",
    ]
