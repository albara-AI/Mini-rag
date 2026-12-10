"""Tests for the base router (GET /api/v1/)."""
from fastapi.testclient import TestClient


def test_welcome_returns_app_name_and_version(client: TestClient, test_env: dict[str, str]) -> None:
    """
    Purpose: The welcome endpoint returns the configured app name and version.
    Args:
        client: app test client.
        test_env: env values applied for the test.
    """
    response = client.get("/api/v1/")

    assert response.status_code == 200
    assert response.json() == {
        "app_name": test_env["APP_NAME"],
        "app_version": test_env["APP_VERSION"],
    }


def test_welcome_unknown_path_returns_404(client: TestClient) -> None:
    """
    Purpose: An unknown path under the API prefix returns 404.
    Args:
        client: app test client.
    """
    response = client.get("/api/v1/does-not-exist")

    assert response.status_code == 404
