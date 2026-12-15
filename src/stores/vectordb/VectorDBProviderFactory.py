"""Builds the right vector DB provider (Qdrant) from the app settings."""
from src.controllers.BaseController import BaseController
from src.helpers.config import Settings

from .VectorDBEnums import VectorDBEnums
from .VectorDBInterface import VectorDBInterface
from .providers import QdrantDBProvider


class VectorDBProviderFactory:
    """
    Purpose: Single place that knows how to create each vector DB provider, so the rest of the app only asks for a name.
    """

    def __init__(self, config: Settings, base_controller: BaseController | None = None) -> None:
        """
        Purpose: Keep the settings and the controller that resolves local database folders.
        Args:
            config: app settings (VECTOR_DB_PATH and VECTOR_DB_DISTANCE_METHOD).
            base_controller: injected controller; defaults to one built from config.
        """
        self.config = config
        self.base_controller = base_controller or BaseController(settings=config)

    def create(self, provider: str) -> VectorDBInterface | None:
        """
        Purpose: Create the provider whose name matches a VectorDBEnums value (not connected yet).
        Args:
            provider: provider name from settings, e.g. "QDRANT".
        Returns:
            A provider ready for connect(), or None if the name is not a known provider.
        Raises:
            ValueError: if VECTOR_DB_PATH is missing or escapes the database folder,
                        or VECTOR_DB_DISTANCE_METHOD is not supported.
        """
        if provider == VectorDBEnums.QDRANT.value:
            if not self.config.VECTOR_DB_PATH:
                raise ValueError("VECTOR_DB_PATH must be set to use the QDRANT provider")

            db_path = self.base_controller.get_database_path(db_name=self.config.VECTOR_DB_PATH)
            return QdrantDBProvider(
                db_path=db_path,
                distance_method=self.config.VECTOR_DB_DISTANCE_METHOD,
            )

        return None
