"""Enum of the "signal" values returned in API responses."""
from enum import Enum

class responses_signal(Enum):
    """
    Purpose: Machine-readable outcome codes sent to clients in the "signal" field.
    """
    FILE_VALIDATED_SUCCESS = "file_validate_successfully"
    FILE_TYPE_NOT_SUPPORTED = "file_type_not_supported"
    FILE_SIZE_EXCEEDED = "file_size_exceeded"
    FILE_UPLOAD_SUCCESS = "file_upload_success"
    FILE_UPLOAD_FAILED = "file_upload_failed"
    PROCESSING_FAILED = "processing failed"
    PROCESSING_SUCCESS = "processing success"