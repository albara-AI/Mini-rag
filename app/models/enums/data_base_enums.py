"""Enum of MongoDB collection names."""
from enum import Enum

class data_base_enums(Enum):
    """
    Purpose: Single source of truth for collection names used by the repositories.
    """
    COLLECTION_PROJECT_NAME = "projects"
    COLLECTION_CHUNK_NAME = "chunks"
    COLLECTION_ASSET_NAME = "assets"