"""Application settings loaded from environment variables and the .env file."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Purpose: Typed app configuration; environment variables override values from .env.
    """

    APP_NAME : str
    APP_VERSION : str
    FILE_ALLOWED_TYPES : list[str]
    FILE_MAX_SIZE : int
    FILE_DEFAULT_CHUNK_SIZE : int
    MONGODB_URL : str
    MONGODB_DATABASE : str
    MONGODB_TIMEOUT_MS : int = 30000

    model_config = SettingsConfigDict(env_file=".env")


def get_settings():
    """
    Purpose: Load the current settings.
    Returns:
        A new Settings instance (reads the environment and .env on every call).
    Raises:
        pydantic.ValidationError: if a required setting is missing or has the wrong type.
    """
    return Settings() # type: ignore
