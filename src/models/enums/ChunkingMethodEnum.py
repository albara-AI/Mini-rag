"""How /process splits a file: by characters (the course default) or by law article."""
from enum import Enum


class ChunkingMethodEnum(Enum):
    """
    Purpose: Values accepted by ProcessRequest.chunking_method.
    """

    CHARACTER = "character"
    ARTICLE = "article"
