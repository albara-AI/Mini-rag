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


def test_validate_upload_file_wrong_type_returns_truthy_string_currently() -> None:
    """
    Purpose: Current bug (S1) - a wrong type returns the string "False types", not False.
    """
    result = data_controllers().validate_upload_file(build_upload("a.exe", "application/x-msdownload", 10))

    assert result == ("False types", "file_type_not_supported")


def test_validate_upload_file_oversized_returns_truthy_string_currently() -> None:
    """
    Purpose: Current bug (S1) - an oversized file returns the string "False size", not False.
    """
    result = data_controllers().validate_upload_file(build_upload("a.txt", "text/plain", ONE_MB + 1))

    assert result == ("False size", "file_size_exceeded")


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
