"""Characterization tests for base_controllers."""
import re

from app.controllers.base_controllers import base_controllers

RANDOM_STRING_PATTERN = re.compile(r"^[a-z0-9]+$")


def test_generate_random_string_default_length_is_12() -> None:
    """
    Purpose: The default random key has 12 characters from [a-z0-9].
    """
    value = base_controllers().generate_random_string()

    assert len(value) == 12
    assert RANDOM_STRING_PATTERN.match(value)


def test_generate_random_string_custom_length() -> None:
    """
    Purpose: A custom length is respected.
    """
    assert len(base_controllers().generate_random_string(length=30)) == 30


def test_generate_random_string_zero_length_returns_empty() -> None:
    """
    Purpose: Edge case - length 0 returns an empty string.
    """
    assert base_controllers().generate_random_string(length=0) == ""


def test_file_dir_points_to_patched_temp_dir(files_dir) -> None:
    """
    Purpose: Tests never write into app/assets/file (conftest redirects file_dir).
    Args:
        files_dir: temp dir fixture.
    """
    assert base_controllers().file_dir == str(files_dir)
