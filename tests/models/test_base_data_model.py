"""Tests for the shared repository base (collection binding and index setup)."""
from typing import Any, ClassVar

from app.models.base_data_model import base_data_model
from app.models.chunk_model import ChunkModel


class FakeSchema:
    """
    Purpose: Minimal schema exposing one unique index for the tests.
    """

    @classmethod
    def get_index(cls) -> list[dict[str, Any]]:
        """
        Purpose: Return a single unique index definition.
        Returns:
            Index definition list.
        """
        return [{"key": [("code", 1)], "name": "code_index_1", "unique": True}]


class FakeModel(base_data_model):
    """
    Purpose: Concrete repository used only to exercise the base class.
    """

    collection_name: ClassVar[str] = "fakes"
    schema_class = FakeSchema


async def test_create_instance_returns_subclass_bound_to_its_collection(mongo_db) -> None:
    """
    Purpose: The factory returns the subclass and binds the subclass collection name.
    Args:
        mongo_db: in-memory database.
    """
    model = await FakeModel.create_instance(db_client=mongo_db)

    assert isinstance(model, FakeModel)
    assert model.collection.name == "fakes"
    assert (await mongo_db["fakes"].index_information())["code_index_1"]["unique"] is True


async def test_init_collection_skips_existing_collection(mongo_db) -> None:
    """
    Purpose: Edge case - an existing collection keeps its indexes untouched (no new index created).
    Args:
        mongo_db: in-memory database.
    """
    await mongo_db["fakes"].insert_one({"code": "x"})

    await FakeModel.create_instance(db_client=mongo_db)

    assert "code_index_1" not in await mongo_db["fakes"].index_information()


async def test_subclasses_use_their_own_collection_names(mongo_db) -> None:
    """
    Purpose: Real repositories still bind their original collection names.
    Args:
        mongo_db: in-memory database.
    """
    chunk_model = await ChunkModel.create_instance(db_client=mongo_db)

    assert chunk_model.collection.name == "chunks"
