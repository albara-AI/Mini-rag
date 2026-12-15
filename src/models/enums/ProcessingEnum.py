"""Enum of file extensions the processing step can load."""
from enum import Enum

class ProcessingEnum(Enum):
    """
    Purpose: Supported file extensions (with the leading dot).
    """
    TXT = ".txt"
    PDF = ".pdf"