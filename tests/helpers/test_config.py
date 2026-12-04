"""Tests for settings loading and caching."""
import pytest
from pydantic import ValidationError

from app.helpers.config import get_settings


def test_get_settings_returns_cached_instance() -> None:
    """
    Purpose: Two calls return the very same Settings object (4.3).
    """
    assert get_settings() is get_settings()


def test_get_settings_reloads_after_cache_clear(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    Purpose: Edge case - clearing the cache picks up a changed environment.
    Args:
        monkeypatch: used to change APP_NAME.
    """
    first = get_settings()
    monkeypatch.setenv("APP_NAME", "renamed")
    get_settings.cache_clear()

    assert get_settings() is not first
    assert get_settings().APP_NAME == "renamed"


def test_get_settings_invalid_value_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    Purpose: Error case - a non-integer FILE_MAX_SIZE fails validation.
    Args:
        monkeypatch: used to break FILE_MAX_SIZE.
    """
    monkeypatch.setenv("FILE_MAX_SIZE", "not-a-number")
    get_settings.cache_clear()

    with pytest.raises(ValidationError):
        get_settings()
