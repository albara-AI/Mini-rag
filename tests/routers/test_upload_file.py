"""API characterization tests for POST /api/v1/data/upload/{project_id}."""
import re
from pathlib import Path
from unittest.mock import patch

from bson.objectid import ObjectId

from tests.routers.conftest import run_async

ONE_MB = 1024 * 1024


def test_upload_success_stores_file_and_asset(upload_file, mongo_db, files_dir: Path) -> None:
    """
    Purpose: A valid upload returns the full success body, writes the file and stores an asset.
    Args:
        upload_file: upload helper.
        mongo_db: in-memory database.
        files_dir: temp files dir.
    """
    response = upload_file("abc1", "my notes.txt", b"hello world")

    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"signal", "file_id", "asset_id", "project_id"}
    assert body["signal"] == "file_upload_success"
    assert re.match(r"^[a-z0-9]{12}_mynotes\.txt$", body["file_id"])
    assert ObjectId.is_valid(body["asset_id"]) and ObjectId.is_valid(body["project_id"])
    assert (files_dir / "abc1" / body["file_id"]).read_bytes() == b"hello world"

    asset = run_async(mongo_db["assets"].find_one({"_id": ObjectId(body["asset_id"])}))
    assert asset["asset_name"] == body["file_id"]
    assert asset["asset_type"] == "file"
    assert asset["asset_size"] == 11
    assert asset["asset_project_id"] == ObjectId(body["project_id"])


def test_upload_twice_reuses_same_project(upload_file) -> None:
    """
    Purpose: Two uploads to the same project id return the same project ObjectId.
    Args:
        upload_file: upload helper.
    """
    first = upload_file("abc1", "a.txt", b"one").json()
    second = upload_file("abc1", "b.txt", b"two").json()

    assert first["project_id"] == second["project_id"]
    assert first["file_id"] != second["file_id"]


def test_upload_wrong_type_returns_400(upload_file, mongo_db, files_dir: Path) -> None:
    """
    Purpose: A disallowed content type is rejected and nothing is stored (fixed in S1).
    Args:
        upload_file: upload helper.
        mongo_db: in-memory database.
        files_dir: temp files dir.
    """
    response = upload_file("abc1", "a.exe", b"MZ", content_type="application/x-msdownload")

    assert response.status_code == 400
    assert response.json() == {"signal": "file_type_not_supported"}
    assert not any((files_dir / "abc1").glob("*"))
    assert run_async(mongo_db["assets"].count_documents({})) == 0


def test_upload_oversized_returns_400(upload_file, files_dir: Path) -> None:
    """
    Purpose: A file over FILE_MAX_SIZE is rejected and not written (fixed in S1).
    Args:
        upload_file: upload helper.
        files_dir: temp files dir.
    """
    response = upload_file("abc1", "big.txt", b"x" * (ONE_MB + 1))

    assert response.status_code == 400
    assert response.json() == {"signal": "file_size_exceeded"}
    assert not any((files_dir / "abc1").glob("*"))


def test_upload_invalid_project_id_returns_422(upload_file, mongo_db) -> None:
    """
    Purpose: A non alphanumeric project id is rejected with 422 before touching the DB (fixed in S4).
    Args:
        upload_file: upload helper.
        mongo_db: in-memory database.
    """
    response = upload_file("bad-id", "a.txt", b"x")

    assert response.status_code == 422
    assert response.json() == {"detail": "project_id must be alphanumeric"}
    assert run_async(mongo_db["projects"].count_documents({})) == 0


def test_upload_arabic_project_id_is_accepted(upload_file, files_dir: Path) -> None:
    """
    Purpose: Edge case - Arabic letters are alphanumeric, so the upload succeeds.
    Args:
        upload_file: upload helper.
        files_dir: temp files dir.
    """
    response = upload_file("مشروع1", "a.txt", b"x")

    assert response.status_code == 200
    assert (files_dir / "مشروع1" / response.json()["file_id"]).exists()


def test_upload_write_error_returns_400(upload_file) -> None:
    """
    Purpose: Error case - a disk write failure returns 400 file_upload_failed.
    Args:
        upload_file: upload helper.
    """
    with patch("aiofiles.open", side_effect=OSError("disk full")):
        response = upload_file("abc1", "a.txt", b"x")

    assert response.status_code == 400
    assert response.json() == {"signal": "file_upload_failed"}


def test_upload_without_file_returns_422(client) -> None:
    """
    Purpose: Error case - a request without the file field fails validation.
    Args:
        client: app test client.
    """
    response = client.post("/api/v1/data/upload/abc1")

    assert response.status_code == 422


def test_upload_exe_disguised_as_text_returns_400(upload_file, files_dir: Path) -> None:
    """
    Purpose: An .exe sent with content-type text/plain is rejected (S5).
    Args:
        upload_file: upload helper.
        files_dir: temp files dir.
    """
    response = upload_file("abc1", "a.exe", b"MZ", content_type="text/plain")

    assert response.status_code == 400
    assert response.json() == {"signal": "file_type_not_supported"}
    assert not any((files_dir / "abc1").glob("*"))


def test_upload_fake_pdf_returns_400(upload_file) -> None:
    """
    Purpose: A file claiming application/pdf without a PDF header is rejected (S5).
    Args:
        upload_file: upload helper.
    """
    response = upload_file("abc1", "a.pdf", b"not a pdf", content_type="application/pdf")

    assert response.status_code == 400
    assert response.json() == {"signal": "file_type_not_supported"}


def test_upload_declared_too_large_is_rejected_before_route(upload_file, mongo_db, files_dir: Path) -> None:
    """
    Purpose: A body over the limit plus multipart overhead is rejected by the middleware,
             so the route never runs (no project document is created) (S6).
    Args:
        upload_file: upload helper.
        mongo_db: in-memory database.
        files_dir: temp files dir.
    """
    response = upload_file("abc1", "big.txt", b"x" * (ONE_MB + 100 * 1024))

    assert response.status_code == 400
    assert response.json() == {"signal": "file_size_exceeded"}
    assert run_async(mongo_db["projects"].count_documents({})) == 0
    assert not (files_dir / "abc1").exists()


def test_upload_just_under_limit_passes_middleware(upload_file) -> None:
    """
    Purpose: Edge case - a file just under FILE_MAX_SIZE still uploads.
    Args:
        upload_file: upload helper.
    """
    response = upload_file("abc1", "ok.txt", b"x" * (ONE_MB - 1024))

    assert response.status_code == 200
