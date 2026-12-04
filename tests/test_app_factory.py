"""Tests for app_factory helpers."""
from collections.abc import Callable

import pytest
from fastapi.testclient import TestClient
from starlette.requests import Request

from app.app_factory import create_app, is_upload_too_large

ONE_MB = 1024 * 1024


def build_request(method: str, path: str, content_length: str | None) -> Request:
    """
    Purpose: Build a bare ASGI request with an optional Content-Length header.
    Args:
        method: HTTP method.
        path: URL path.
        content_length: header value or None.
    Returns:
        Starlette Request.
    """
    headers = [] if content_length is None else [(b"content-length", content_length.encode())]
    return Request({"type": "http", "method": method, "path": path, "headers": headers, "query_string": b""})


def test_is_upload_too_large_true_over_limit() -> None:
    """
    Purpose: An upload declaring more than limit + overhead is too large.
    """
    assert is_upload_too_large(build_request("POST", "/api/v1/data/upload/a1", str(2 * ONE_MB))) is True


def test_is_upload_too_large_false_without_header() -> None:
    """
    Purpose: Edge case - no Content-Length (chunked) is left to the controller check.
    """
    assert is_upload_too_large(build_request("POST", "/api/v1/data/upload/a1", None)) is False


def test_is_upload_too_large_ignores_other_paths_and_bad_values() -> None:
    """
    Purpose: Error case - other routes and non-numeric headers are never rejected here.
    """
    assert is_upload_too_large(build_request("POST", "/api/v1/data/process/a1", str(5 * ONE_MB))) is False
    assert is_upload_too_large(build_request("POST", "/api/v1/data/upload/a1", "abc")) is False


def test_mongo_client_uses_default_timeout(client) -> None:
    """
    Purpose: Without MONGODB_TIMEOUT_MS the client keeps Motor's 30 s server selection timeout (S12).
    Args:
        client: app test client (startup already ran).
    """
    assert client.app.mongo_conn.options.server_selection_timeout == 30.0


def test_mongo_client_timeout_comes_from_settings(client_factory_env, monkeypatch) -> None:
    """
    Purpose: MONGODB_TIMEOUT_MS from the environment is passed to the client.
    Args:
        client_factory_env: builds a started app after env changes.
        monkeypatch: used to set the env var.
    """
    monkeypatch.setenv("MONGODB_TIMEOUT_MS", "5000")

    with client_factory_env() as test_client:
        assert test_client.app.mongo_conn.options.server_selection_timeout == 5.0


@pytest.fixture
def client_factory_env() -> Callable[[], TestClient]:
    """
    Purpose: Return a builder for a fresh TestClient, so env changes made in the test apply at startup.
    Returns:
        Function that creates a TestClient around a new app.
    """
    return lambda: TestClient(create_app())
