"""API characterization tests for POST /api/v1/data/process/{project_id}."""
from pathlib import Path

import pytest

from tests.routers.conftest import build_pdf_bytes, run_async

SAMPLE_TEXT = ("RAG splits documents into chunks. " * 12).encode()


def count_chunks(mongo_db) -> int:
    """
    Purpose: Count all stored chunks.
    Args:
        mongo_db: in-memory database.
    Returns:
        Number of chunk documents.
    """
    return run_async(mongo_db["chunks"].count_documents({}))


def test_process_txt_success(upload_file, process_file, mongo_db) -> None:
    """
    Purpose: A stored .txt file is chunked, stored, and the count returned.
    Args:
        upload_file: upload helper.
        process_file: process helper.
        mongo_db: in-memory database.
    """
    file_id = upload_file("abc1", "a.txt", SAMPLE_TEXT).json()["file_id"]

    response = process_file("abc1", file_id)

    assert response.status_code == 200
    assert response.json() == {"signal": "processing success", "inserted_chunks": 5}
    assert count_chunks(mongo_db) == 5


def test_process_custom_chunk_size(upload_file, process_file) -> None:
    """
    Purpose: chunck_size and overlap_size from the body are used.
    Args:
        upload_file: upload helper.
        process_file: process helper.
    """
    file_id = upload_file("abc1", "a.txt", SAMPLE_TEXT).json()["file_id"]

    response = process_file("abc1", file_id, chunck_size=50, overlap_size=0)

    assert response.json() == {"signal": "processing success", "inserted_chunks": 9}


def test_process_unsupported_extension_returns_400(process_file) -> None:
    """
    Purpose: Error case - an unsupported extension returns 400 "processing failed".
    Args:
        process_file: process helper.
    """
    response = process_file("abc1", "a.docx")

    assert response.status_code == 400
    assert response.json() == {"signal": "processing failed"}


def test_process_pdf_returns_200(upload_file, process_file) -> None:
    """
    Purpose: A PDF is chunked and stored (fixed in B2).
    Args:
        upload_file: upload helper.
        process_file: process helper.
    """
    file_id = upload_file("abc1", "a.pdf", build_pdf_bytes("hello pdf"), "application/pdf").json()["file_id"]

    response = process_file("abc1", file_id)

    assert response.status_code == 200
    assert response.json()["signal"] == "processing success"
    assert response.json()["inserted_chunks"] > 0


def test_process_missing_file_returns_500(process_file) -> None:
    """
    Purpose: Error case - a file id that does not exist on disk returns 500.
    Args:
        process_file: process helper.
    """
    assert process_file("abc1", "missing.txt").status_code == 500


def test_process_path_traversal_returns_400(process_file, mongo_db, files_dir: Path) -> None:
    """
    Purpose: A "../" file id can no longer read files outside the project (fixed in S2).
    Args:
        process_file: process helper.
        mongo_db: in-memory database.
        files_dir: temp files dir.
    """
    other_dir = files_dir / "other"
    other_dir.mkdir(parents=True)
    (other_dir / "secret.txt").write_text("secret content from another project")

    response = process_file("abc1", "../other/secret.txt")

    assert response.status_code == 400
    assert response.json() == {"signal": "processing failed"}
    assert count_chunks(mongo_db) == 0


@pytest.mark.parametrize("file_id", ["/etc/hostname.txt", "../other/x.txt", "..\\x.txt", "sub/x.txt"])
def test_process_unsafe_file_ids_return_400(process_file, file_id: str) -> None:
    """
    Purpose: Absolute paths, parent references and separators are all rejected with 400.
    Args:
        process_file: process helper.
        file_id: unsafe file id.
    """
    response = process_file("abc1", file_id)

    assert response.status_code == 400
    assert response.json() == {"signal": "processing failed"}


def test_process_empty_file_with_reset_keeps_chunks(upload_file, process_file, mongo_db) -> None:
    """
    Purpose: A failed (empty) processing with do_reset=1 keeps the old chunks (fixed in B4).
    Args:
        upload_file: upload helper.
        process_file: process helper.
        mongo_db: in-memory database.
    """
    good_id = upload_file("abc1", "a.txt", SAMPLE_TEXT).json()["file_id"]
    process_file("abc1", good_id)
    empty_id = upload_file("abc1", "empty.txt", b"").json()["file_id"]

    response = process_file("abc1", empty_id, do_reset=1)

    assert response.status_code == 400
    assert response.json() == {"signal": "processing failed"}
    assert count_chunks(mongo_db) == 5


def test_process_without_reset_accumulates_and_reset_restores(upload_file, process_file, mongo_db) -> None:
    """
    Purpose: do_reset=0 appends chunks; do_reset=1 replaces them.
    Args:
        upload_file: upload helper.
        process_file: process helper.
        mongo_db: in-memory database.
    """
    file_id = upload_file("abc1", "a.txt", SAMPLE_TEXT).json()["file_id"]

    process_file("abc1", file_id, do_reset=0)
    process_file("abc1", file_id, do_reset=0)
    assert count_chunks(mongo_db) == 10

    process_file("abc1", file_id, do_reset=1)
    assert count_chunks(mongo_db) == 5


def test_process_reset_only_touches_own_project(upload_file, process_file, mongo_db) -> None:
    """
    Purpose: Resetting one project keeps another project's chunks.
    Args:
        upload_file: upload helper.
        process_file: process helper.
        mongo_db: in-memory database.
    """
    first_id = upload_file("abc1", "a.txt", SAMPLE_TEXT).json()["file_id"]
    second_id = upload_file("xyz2", "a.txt", SAMPLE_TEXT).json()["file_id"]
    process_file("abc1", first_id)
    process_file("xyz2", second_id)

    process_file("abc1", first_id, do_reset=1)

    assert count_chunks(mongo_db) == 10


def test_process_without_file_id_returns_422(client) -> None:
    """
    Purpose: Error case - file_id is required by the request schema.
    Args:
        client: app test client.
    """
    response = client.post("/api/v1/data/process/abc1", json={})

    assert response.status_code == 422


def test_process_invalid_project_id_returns_422(process_file) -> None:
    """
    Purpose: Error case - a non alphanumeric project id is rejected with 422 (S4).
    Args:
        process_file: process helper.
    """
    response = process_file("bad-id", "a.txt")

    assert response.status_code == 422
    assert response.json() == {"detail": "project_id must be alphanumeric"}


@pytest.mark.parametrize("body", [{"chunck_size": 0}, {"chunck_size": 5, "overlap_size": 10}, {"overlap_size": -1}])
def test_process_invalid_sizes_return_422(process_file, body: dict) -> None:
    """
    Purpose: Invalid sizes are rejected with 422 instead of crashing with 500 (S11).
    Args:
        process_file: process helper.
        body: invalid size fields.
    """
    response = process_file("abc1", "a.txt", **body)

    assert response.status_code == 422
