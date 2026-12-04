"""Tests for the process use case in process_controllers (4.9)."""
from pathlib import Path

from bson.objectid import ObjectId
from langchain_core.documents import Document

from app.controllers.process_controllers import ProcessOptions, ProcessResult, process_controllers

SAMPLE_TEXT = "RAG splits documents into chunks. " * 12


async def test_process_project_file_inserts_chunks(mongo_db, files_dir: Path) -> None:
    """
    Purpose: Happy path - a stored .txt is chunked and stored for the project.
    Args:
        mongo_db: in-memory database.
        files_dir: temp files dir.
    """
    controller = process_controllers(project_id="p1")
    (files_dir / "p1" / "a.txt").write_text(SAMPLE_TEXT)

    result = await controller.process_project_file(db_client=mongo_db, options=ProcessOptions(file_id="a.txt"))

    assert result == ProcessResult(is_success=True, signal="processing success", inserted_chunks=5)
    project = await mongo_db["projects"].find_one({"project_id": "p1"})
    assert await mongo_db["chunks"].count_documents({"chunk_project_id": project["_id"]}) == 5


async def test_process_project_file_unsupported_type_fails(mongo_db) -> None:
    """
    Purpose: Error case - an unsupported extension returns processing failed.
    Args:
        mongo_db: in-memory database.
    """
    result = await process_controllers(project_id="p1").process_project_file(
        db_client=mongo_db, options=ProcessOptions(file_id="a.docx")
    )

    assert result == ProcessResult(is_success=False, signal="processing failed")


async def test_process_project_file_empty_file_with_reset_keeps_chunks(mongo_db, files_dir: Path) -> None:
    """
    Purpose: Edge case - an empty file fails before the reset, so existing chunks stay.
    Args:
        mongo_db: in-memory database.
        files_dir: temp files dir.
    """
    controller = process_controllers(project_id="p1")
    (files_dir / "p1" / "a.txt").write_text(SAMPLE_TEXT)
    (files_dir / "p1" / "e.txt").write_text("")
    await controller.process_project_file(db_client=mongo_db, options=ProcessOptions(file_id="a.txt"))

    result = await controller.process_project_file(db_client=mongo_db, options=ProcessOptions(file_id="e.txt", do_reset=1))

    assert result.is_success is False
    assert await mongo_db["chunks"].count_documents({}) == 5


def test_build_chunk_records_numbers_from_one_and_keeps_metadata() -> None:
    """
    Purpose: Records are ordered from 1 and carry text, metadata and project id.
    """
    project_id = ObjectId()
    chunks = [Document(page_content="a", metadata={"page": 1}), Document(page_content="b", metadata={})]

    records = process_controllers(project_id="p1").build_chunk_records(file_chunks=chunks, project_object_id=project_id)

    assert [(r.chunk_order, r.chunk_text, r.chunk_metadata) for r in records] == [(1, "a", {"page": 1}), (2, "b", {})]
    assert all(r.chunk_project_id == project_id for r in records)


def test_build_chunk_records_empty_input_returns_empty_list() -> None:
    """
    Purpose: Edge case - no chunks give no records.
    """
    assert process_controllers(project_id="p1").build_chunk_records(file_chunks=[], project_object_id=ObjectId()) == []
