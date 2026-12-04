"""Characterization tests for ChunkModel."""
from unittest.mock import patch

from bson.objectid import ObjectId

from app.models.chunk_model import ChunkModel
from app.models.db_schemes.data_chunk import DataChunk


def build_chunks(project_id: ObjectId, count: int) -> list[DataChunk]:
    """
    Purpose: Build `count` chunks for a project.
    Args:
        project_id: owning project ObjectId.
        count: number of chunks.
    Returns:
        List of DataChunk (not stored).
    """
    return [
        DataChunk(chunk_text=f"text {i}", chunk_metadata={}, chunk_order=i + 1, chunk_project_id=project_id)
        for i in range(count)
    ]


async def test_init_collection_creates_chunk_index(mongo_db) -> None:
    """
    Purpose: A new chunks collection gets the non-unique project index.
    Args:
        mongo_db: in-memory database.
    """
    await ChunkModel.create_instance(db_client=mongo_db)

    indexes = await mongo_db["chunks"].index_information()

    assert indexes["chunk_project_id_index_1"]["key"] == [("chunk_project_id", 1)]


async def test_insert_many_chunks_batches_by_100(mongo_db) -> None:
    """
    Purpose: 250 chunks are written in 3 bulk_write calls and the count is returned.
    Args:
        mongo_db: in-memory database.
    """
    model = await ChunkModel.create_instance(db_client=mongo_db)
    original_bulk_write = model.collection.bulk_write

    with patch.object(model.collection, "bulk_write", side_effect=original_bulk_write) as bulk_write:
        inserted = await model.insert_many_chunks(chunks=build_chunks(ObjectId(), 250))

    assert inserted == 250
    assert bulk_write.call_count == 3
    assert await mongo_db["chunks"].count_documents({}) == 250


async def test_insert_many_chunks_empty_list_returns_zero(mongo_db) -> None:
    """
    Purpose: Edge case - no chunks means no writes and 0 returned.
    Args:
        mongo_db: in-memory database.
    """
    model = await ChunkModel.create_instance(db_client=mongo_db)

    assert await model.insert_many_chunks(chunks=[]) == 0


async def test_delete_chunks_by_project_id_only_deletes_that_project(mongo_db) -> None:
    """
    Purpose: Only the given project's chunks are deleted and the count is returned.
    Args:
        mongo_db: in-memory database.
    """
    model = await ChunkModel.create_instance(db_client=mongo_db)
    target, other = ObjectId(), ObjectId()
    await model.insert_many_chunks(chunks=build_chunks(target, 3) + build_chunks(other, 2))

    deleted = await model.delete_chunks_by_project_id(project_id=target)

    assert deleted == 3
    assert await mongo_db["chunks"].count_documents({}) == 2
