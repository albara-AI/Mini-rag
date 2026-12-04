"""Characterization tests for project_model."""
import pytest
from pydantic import ValidationError

from app.models.project_models import project_model


async def test_init_collection_creates_unique_project_index(mongo_db) -> None:
    """
    Purpose: A new projects collection gets the unique project_id index.
    Args:
        mongo_db: in-memory database.
    """
    await project_model.create_instance(db_client=mongo_db)

    indexes = await mongo_db["projects"].index_information()

    assert indexes["project_id_index_1"]["key"] == [("project_id", 1)]
    assert indexes["project_id_index_1"]["unique"] is True


async def test_get_project_or_create_one_creates_then_reuses(mongo_db) -> None:
    """
    Purpose: First call inserts the project, second call returns the same document.
    Args:
        mongo_db: in-memory database.
    """
    model = await project_model.create_instance(db_client=mongo_db)

    created = await model.get_project_or_create_one(project_id="abc1")
    fetched = await model.get_project_or_create_one(project_id="abc1")

    assert created.id is not None
    assert fetched.id == created.id
    assert await mongo_db["projects"].count_documents({}) == 1


async def test_get_project_or_create_one_accepts_arabic_alnum(mongo_db) -> None:
    """
    Purpose: Edge case - str.isalnum accepts Arabic letters and digits.
    Args:
        mongo_db: in-memory database.
    """
    model = await project_model.create_instance(db_client=mongo_db)

    project = await model.get_project_or_create_one(project_id="مشروع1")

    assert project.project_id == "مشروع1"


async def test_get_project_or_create_one_rejects_non_alnum(mongo_db) -> None:
    """
    Purpose: Error case - a non alphanumeric id raises ValidationError and nothing is stored.
    Args:
        mongo_db: in-memory database.
    """
    model = await project_model.create_instance(db_client=mongo_db)

    with pytest.raises(ValidationError):
        await model.get_project_or_create_one(project_id="bad-id")

    assert await mongo_db["projects"].count_documents({}) == 0
