"""Application settings loaded from environment variables and the .env file."""
from functools import lru_cache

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
    
    GENERATION_BACKEND : str 
    EMBEDDING_BACKEND : str 

    OPENAI_API_KEY : str |None = None
    OPENAI_API_URL : str |None = None

    COHERE_API_KEY : str |None = None

    GENERATION_MODEL_ID : str |None = None
    EMBEDDING_MODEL_ID : str |None = None
    EMBEDDING_MODEL_SIZE : int |None = None

    DEFAULT_INPUT_MAX_CHARACTERS : int |None = None
    DEFAULT_GENERATION_MAX_OUTPUT_TOKENS : int |None = None
    DEFAULT_GENERATION_TEMPERATURE : float |None = None

    # Optional until a VectorDBProviderFactory reads them; values must match VectorDBEnums / DistanceMethodEnums.
    VECTOR_DB_BACKEND : str |None = None
    VECTOR_DB_PATH : str |None = None
    VECTOR_DB_DISTANCE_METHOD : str |None = None

    # Prompt template languages: folder names under src/stores/llm/templates/locales/.
    PRIMARY_LANG : str = "en"
    DEFAULT_LANG : str = "en"

    model_config = SettingsConfigDict(env_file=".env")


@lru_cache
def get_settings() -> Settings:
    """
    Purpose: Load the current settings.
    Returns:
        The cached Settings instance (environment and .env are read once per process;
        call get_settings.cache_clear() to reload).
    Raises:
        pydantic.ValidationError: if a required setting is missing or has the wrong type.
    """
    return Settings() # pyright: ignore[reportCallIssue]
