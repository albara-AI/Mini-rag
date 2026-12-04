"""Shared pytest fixtures: fake settings, in-memory MongoDB and a temp files dir."""
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from mongomock_motor import AsyncMongoMockClient

from app.app_factory import create_app
from app.controllers.base_controllers import base_controllers
from app.helpers.config import get_settings

TEST_ENV = {
    "APP_NAME": "mini-rag-test",
    "APP_VERSION": "0.0.1-test",
    "FILE_ALLOWED_TYPES": '["text/plain","application/pdf"]',
    "FILE_MAX_SIZE": "1",
    "FILE_DEFAULT_CHUNK_SIZE": "512000",
    "MONGODB_URL": "mongodb://localhost:1",
    "MONGODB_DATABASE": "mini_rag_test",
}


@pytest.fixture(autouse=True)
def test_env(monkeypatch: pytest.MonkeyPatch) -> Iterator[dict[str, str]]:
    """
    Purpose: Provide deterministic settings through env vars for every test.
    Args:
        monkeypatch: pytest fixture used to set env vars for the test only.
    Returns:
        The env values that were applied.
    """
    for key, value in TEST_ENV.items():
        monkeypatch.setenv(key, value)
    # get_settings is cached; clear it so every test reads the env it just set.
    get_settings.cache_clear()
    yield TEST_ENV
    get_settings.cache_clear()


@pytest.fixture(autouse=True)
def files_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """
    Purpose: Redirect every controller's file_dir to a temp folder so tests never touch app/assets.
    Args:
        tmp_path: per-test temp directory.
        monkeypatch: pytest fixture used to wrap base_controllers.__init__.
    Returns:
        The temp directory used as file_dir.
    """
    target_dir = tmp_path / "files"
    original_init = base_controllers.__init__

    def patched_init(self, *args, **kwargs) -> None:
        """
        Purpose: Run the real constructor, then point file_dir at the temp folder.
        Args:
            *args: forwarded constructor args.
            **kwargs: forwarded constructor kwargs.
        """
        original_init(self, *args, **kwargs)
        self.file_dir = str(target_dir)

    monkeypatch.setattr(base_controllers, "__init__", patched_init)
    return target_dir


@pytest.fixture
def mongo_db():
    """
    Purpose: Provide a fresh in-memory MongoDB database per test.
    Returns:
        A mongomock-motor database object.
    """
    return AsyncMongoMockClient()["mini_rag_test"]


@pytest.fixture
def client(mongo_db) -> Iterator[TestClient]:
    """
    Purpose: Build the real app, run its startup, then swap the DB for the in-memory one.
    Args:
        mongo_db: in-memory database fixture.
    Returns:
        A TestClient that returns 500 responses instead of raising server errors.
    """
    app = create_app()
    with TestClient(app, raise_server_exceptions=False) as test_client:
        # Set both locations so the fixture survives moving the client to app.state.
        app.db_client = mongo_db
        app.state.db_client = mongo_db
        yield test_client
