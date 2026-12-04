"""Tests for the upload use case in data_controllers (4.8)."""
import io
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest
from bson.objectid import ObjectId
from fastapi import UploadFile
from pymongo.errors import DuplicateKeyError
from starlette.datastructures import Headers

from app.controllers.data_controllers import UploadResult, data_controllers


def build_upload(filename: str, content: bytes, content_type: str = "text/plain") -> UploadFile:
    """
    Purpose: Build an UploadFile with real content and matching size.
    Args:
        filename: client file name.
        content: file bytes.
        content_type: client content type.
    Returns:
        UploadFile instance.
    """
    return UploadFile(file=io.BytesIO(content), filename=filename, size=len(content), headers=Headers({"content-type": content_type}))


async def test_upload_project_file_success_stores_file_and_asset(mongo_db, files_dir: Path) -> None:
    """
    Purpose: Happy path returns all ids, writes the file and stores the asset.
    Args:
        mongo_db: in-memory database.
        files_dir: temp files dir.
    """
    result = await data_controllers().upload_project_file(db_client=mongo_db, project_id="p1", file=build_upload("a.txt", b"abc"))

    assert result.is_success is True
    assert result.signal == "file_upload_success"
    assert (files_dir / "p1" / result.file_id).read_bytes() == b"abc"
    asset = await mongo_db["assets"].find_one({"_id": ObjectId(result.asset_id)})
    assert asset["asset_project_id"] == ObjectId(result.project_id)


async def test_upload_project_file_invalid_type_returns_failure(mongo_db) -> None:
    """
    Purpose: Error case - validation failure returns the signal and stores no asset.
    Args:
        mongo_db: in-memory database.
    """
    result = await data_controllers().upload_project_file(
        db_client=mongo_db, project_id="p1", file=build_upload("a.exe", b"MZ", "application/x-msdownload")
    )

    assert result == UploadResult(is_success=False, signal="file_type_not_supported")
    assert await mongo_db["assets"].count_documents({}) == 0


async def test_upload_project_file_save_failure_returns_upload_failed(mongo_db) -> None:
    """
    Purpose: Error case - a failed disk write returns file_upload_failed and stores no asset.
    Args:
        mongo_db: in-memory database.
    """
    with patch.object(data_controllers, "save_uploaded_file", AsyncMock(return_value=False)):
        result = await data_controllers().upload_project_file(db_client=mongo_db, project_id="p1", file=build_upload("a.txt", b"x"))

    assert result == UploadResult(is_success=False, signal="file_upload_failed")
    assert await mongo_db["assets"].count_documents({}) == 0


async def test_create_file_asset_records_size(mongo_db, tmp_path: Path) -> None:
    """
    Purpose: The asset gets type "file", the stored name and the size on disk.
    Args:
        mongo_db: in-memory database.
        tmp_path: per-test temp dir.
    """
    stored = tmp_path / "k_a.txt"
    stored.write_bytes(b"12345")

    asset = await data_controllers().create_file_asset(
        db_client=mongo_db, project_object_id=ObjectId(), file_id="k_a.txt", file_path=str(stored)
    )

    assert (asset.asset_type, asset.asset_name, asset.asset_size) == ("file", "k_a.txt", 5)


async def test_create_file_asset_duplicate_name_raises(mongo_db, tmp_path: Path) -> None:
    """
    Purpose: Error case - the same name twice in one project violates the unique index.
    Args:
        mongo_db: in-memory database.
        tmp_path: per-test temp dir.
    """
    stored = tmp_path / "k_a.txt"
    stored.write_bytes(b"1")
    project_id = ObjectId()
    controller = data_controllers()
    await controller.create_file_asset(db_client=mongo_db, project_object_id=project_id, file_id="k_a.txt", file_path=str(stored))

    with pytest.raises(DuplicateKeyError):
        await controller.create_file_asset(db_client=mongo_db, project_object_id=project_id, file_id="k_a.txt", file_path=str(stored))
