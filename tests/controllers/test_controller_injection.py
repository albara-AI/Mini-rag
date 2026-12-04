"""Tests for dependency injection into the controllers (4.6)."""
from pathlib import Path

from app.controllers.base_controllers import base_controllers
from app.controllers.data_controllers import data_controllers
from app.controllers.process_controllers import process_controllers
from app.helpers.config import Settings

ONE_MB = 1024 * 1024


class FakeProjectController:
    """
    Purpose: Stand-in project helper that records calls and returns a fixed folder.
    """

    def __init__(self, folder: Path) -> None:
        """
        Purpose: Remember the folder to return.
        Args:
            folder: path returned for every project.
        """
        self.folder = folder
        self.calls: list[str] = []

    def get_project_path(self, project_id: str) -> str:
        """
        Purpose: Record the call and return the fixed folder.
        Args:
            project_id: requested project id.
        Returns:
            The fixed folder path.
        """
        self.calls.append(project_id)
        self.folder.mkdir(parents=True, exist_ok=True)
        return str(self.folder)


def build_settings(**overrides: object) -> Settings:
    """
    Purpose: Build explicit Settings without reading the environment defaults.
    Args:
        **overrides: field values to change.
    Returns:
        Settings instance.
    """
    values = {
        "APP_NAME": "injected",
        "APP_VERSION": "9",
        "FILE_ALLOWED_TYPES": ["text/plain"],
        "FILE_MAX_SIZE": 5,
        "FILE_DEFAULT_CHUNK_SIZE": 10,
        "MONGODB_URL": "mongodb://x",
        "MONGODB_DATABASE": "x",
    }
    values.update(overrides)
    return Settings(**values)


def test_base_controller_uses_injected_settings() -> None:
    """
    Purpose: Injected settings replace the cached global settings.
    """
    settings = build_settings()

    assert base_controllers(settings=settings).app_settings is settings


def test_data_controller_size_limit_comes_from_injected_settings() -> None:
    """
    Purpose: A 2 MB file passes with an injected 5 MB limit (env limit is 1 MB).
    """
    import io

    from fastapi import UploadFile
    from starlette.datastructures import Headers

    upload = UploadFile(file=io.BytesIO(b"x"), filename="a.txt", size=2 * ONE_MB, headers=Headers({"content-type": "text/plain"}))

    assert data_controllers(settings=build_settings()).validate_upload_file(upload)[0] is True


def test_data_controller_uses_injected_project_controller(tmp_path: Path) -> None:
    """
    Purpose: generate_unique_filepath asks the injected helper for the folder.
    Args:
        tmp_path: per-test temp dir.
    """
    fake = FakeProjectController(tmp_path / "fake")

    file_path, file_id = data_controllers(project_controller=fake).generate_unique_filepath("a.txt", "p1")

    assert fake.calls == ["p1"]
    assert file_path == str(tmp_path / "fake" / file_id)


def test_process_controller_uses_injected_project_controller(tmp_path: Path) -> None:
    """
    Purpose: process_controllers resolves its folder through the injected helper.
    Args:
        tmp_path: per-test temp dir.
    """
    fake = FakeProjectController(tmp_path / "fake")

    controller = process_controllers(project_id="p1", project_controller=fake)

    assert controller.project_path == str(tmp_path / "fake")
    assert fake.calls == ["p1"]
