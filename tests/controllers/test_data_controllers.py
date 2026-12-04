"""Characterization tests for data_controllers (current behavior, bugs included)."""
import io
import os
import re
from unittest.mock import patch

from fastapi import UploadFile
from starlette.datastructures import Headers

from app.controllers.data_controllers import data_controllers

ONE_MB = 1024 * 1024


def build_upload(filename: str, content_type: str, size: int) -> UploadFile:
    """
    Purpose: Build an UploadFile with a given content type and declared size.
    Args:
        filename: client file name.
        content_type: client content-type header.
        size: declared size in bytes.
    Returns:
        UploadFile instance.
    """
    return UploadFile(
        file=io.BytesIO(b"x"),
        filename=filename,
        size=size,
        headers=Headers({"content-type": content_type}),
    )


def test_validate_upload_file_accepts_allowed_type_and_size() -> None:
    """
    Purpose: A text/plain file under the limit is valid.
    """
    result = data_controllers().validate_upload_file(build_upload("a.txt", "text/plain", 10))

    assert result == (True, "file_upload_success")


def test_validate_upload_file_wrong_type_returns_false() -> None:
    """
    Purpose: A disallowed content type is rejected with False (fixed in S1).
    """
    result = data_controllers().validate_upload_file(build_upload("a.exe", "application/x-msdownload", 10))

    assert result == (False, "file_type_not_supported")


def test_validate_upload_file_oversized_returns_false() -> None:
    """
    Purpose: A file over FILE_MAX_SIZE is rejected with False (fixed in S1).
    """
    result = data_controllers().validate_upload_file(build_upload("a.txt", "text/plain", ONE_MB + 1))

    assert result == (False, "file_size_exceeded")


def test_validate_upload_file_exact_limit_is_valid() -> None:
    """
    Purpose: Edge case - a file of exactly FILE_MAX_SIZE MB is still valid.
    """
    result = data_controllers().validate_upload_file(build_upload("a.txt", "text/plain", ONE_MB))

    assert result[0] is True


def test_get_clean_file_name_removes_spaces_and_special_chars() -> None:
    """
    Purpose: Spaces and special characters are removed (not replaced).
    """
    assert data_controllers().get_clean_file_name(orig_file_name="  my file!.txt ") == "myfile.txt"


def test_get_clean_file_name_keeps_arabic_and_underscore() -> None:
    """
    Purpose: Unicode word characters and underscores survive cleaning.
    """
    assert data_controllers().get_clean_file_name(orig_file_name="ملف_1.pdf") == "ملف_1.pdf"


def test_get_clean_file_name_only_special_chars_returns_empty() -> None:
    """
    Purpose: Edge case - a name made only of special chars becomes empty.
    """
    assert data_controllers().get_clean_file_name(orig_file_name="!@#$") == ""


def test_generate_unique_filepath_format(files_dir) -> None:
    """
    Purpose: The file id is "<12 random>_<clean name>" inside the project folder.
    Args:
        files_dir: temp dir fixture.
    """
    file_path, file_id = data_controllers().generate_unique_filepath(orig_file_name="my file.txt", project_id="1")

    assert re.match(r"^[a-z0-9]{12}_myfile\.txt$", file_id)
    assert file_path == os.path.join(str(files_dir), "1", file_id)
    assert os.path.isdir(os.path.join(str(files_dir), "1"))


def test_generate_unique_filepath_retries_on_collision(files_dir) -> None:
    """
    Purpose: When the generated path exists, a new random key is drawn.
    Args:
        files_dir: temp dir fixture.
    """
    project_dir = files_dir / "1"
    project_dir.mkdir(parents=True)
    (project_dir / "aaaaaaaaaaaa_a.txt").write_text("taken")
    keys = iter(["aaaaaaaaaaaa", "bbbbbbbbbbbb"])

    with patch.object(data_controllers, "generate_random_string", side_effect=lambda *a, **k: next(keys)):
        file_path, file_id = data_controllers().generate_unique_filepath(orig_file_name="a.txt", project_id="1")

    assert file_id == "bbbbbbbbbbbb_a.txt"
    assert file_path == str(project_dir / "bbbbbbbbbbbb_a.txt")


def build_upload_with_content(filename: str, content_type: str, content: bytes) -> UploadFile:
    """
    Purpose: Build an UploadFile whose declared size matches real content.
    Args:
        filename: client file name.
        content_type: client content-type header.
        content: file bytes.
    Returns:
        UploadFile instance.
    """
    return UploadFile(
        file=io.BytesIO(content),
        filename=filename,
        size=len(content),
        headers=Headers({"content-type": content_type}),
    )


def test_validate_upload_file_rejects_unsupported_extension_with_allowed_type() -> None:
    """
    Purpose: Error case - an allowed content type cannot hide an unsupported extension (S5).
    """
    result = data_controllers().validate_upload_file(build_upload("a.exe", "text/plain", 10))

    assert result == (False, "file_type_not_supported")


def test_validate_upload_file_accepts_uppercase_extension() -> None:
    """
    Purpose: Edge case - extensions are compared case-insensitively.
    """
    result = data_controllers().validate_upload_file(build_upload("NOTES.TXT", "text/plain", 10))

    assert result[0] is True


def test_validate_upload_file_rejects_fake_pdf() -> None:
    """
    Purpose: Error case - application/pdf without the %PDF- header is rejected (S5).
    """
    upload = build_upload_with_content("a.pdf", "application/pdf", b"MZ not a pdf")

    assert data_controllers().validate_upload_file(upload) == (False, "file_type_not_supported")


def test_validate_upload_file_accepts_real_pdf_and_rewinds() -> None:
    """
    Purpose: A real PDF header passes and the read position is restored for saving.
    """
    upload = build_upload_with_content("a.pdf", "application/pdf", b"%PDF-1.7 rest")

    assert data_controllers().validate_upload_file(upload)[0] is True
    assert upload.file.read() == b"%PDF-1.7 rest"


def test_has_supported_extension_without_extension_is_false() -> None:
    """
    Purpose: Edge case - a name without extension is not supported.
    """
    assert data_controllers().has_supported_extension(file_name="README") is False


def test_build_file_id_joins_key_and_name() -> None:
    """
    Purpose: The stored name is "<key>_<name>".
    """
    assert data_controllers().build_file_id(random_key="abc123", cleaned_file_name="a.txt") == "abc123_a.txt"


def test_build_file_id_with_empty_name_keeps_separator() -> None:
    """
    Purpose: Edge case - an empty cleaned name still yields "<key>_".
    """
    assert data_controllers().build_file_id(random_key="abc123", cleaned_file_name="") == "abc123_"


async def test_save_uploaded_file_writes_all_bytes(tmp_path) -> None:
    """
    Purpose: The whole upload is streamed to the destination path.
    Args:
        tmp_path: per-test temp dir.
    """
    destination = tmp_path / "out.txt"
    upload = build_upload_with_content("a.txt", "text/plain", b"hello " * 1000)

    assert await data_controllers().save_uploaded_file(file=upload, file_path=str(destination)) is True
    assert destination.read_bytes() == b"hello " * 1000


async def test_save_uploaded_file_empty_upload_creates_empty_file(tmp_path) -> None:
    """
    Purpose: Edge case - an empty upload still creates an empty file.
    Args:
        tmp_path: per-test temp dir.
    """
    destination = tmp_path / "empty.txt"

    assert await data_controllers().save_uploaded_file(file=build_upload_with_content("e.txt", "text/plain", b""), file_path=str(destination))
    assert destination.read_bytes() == b""


async def test_save_uploaded_file_returns_false_on_write_error(tmp_path) -> None:
    """
    Purpose: Error case - an unwritable destination returns False instead of raising.
    Args:
        tmp_path: per-test temp dir.
    """
    missing_dir_path = tmp_path / "no-such-dir" / "a.txt"

    result = await data_controllers().save_uploaded_file(
        file=build_upload_with_content("a.txt", "text/plain", b"x"), file_path=str(missing_dir_path)
    )

    assert result is False
