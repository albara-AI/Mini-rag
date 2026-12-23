"""Request body schemas for the data router."""
from pydantic import BaseModel, Field, model_validator

from src.helpers.Constants import DEFAULT_CHUNK_SIZE, DEFAULT_OVERLAP_SIZE, MAX_FILE_ID_LENGTH


class ProcessRequest(BaseModel):
    """
    Purpose: Body of POST /process - which stored file to chunk (all project files when file_id is empty) and how.
    """

    # Optional like the course: without it every file of the project is processed.
    file_id : str | None = Field(default=None, max_length=MAX_FILE_ID_LENGTH)
    chunk_size : int = Field(default=DEFAULT_CHUNK_SIZE, gt=0)
    overlap_size : int = Field(default=DEFAULT_OVERLAP_SIZE, ge=0)
    do_reset : int = 0

    @model_validator(mode="after")
    def validate_overlap_smaller_than_chunk(self) -> "ProcessRequest":
        """
        Purpose: Reject overlap values the text splitter cannot use.
        Returns:
            The validated request.
        Raises:
            ValueError: if overlap_size is not smaller than chunk_size.
        """
        if self.overlap_size >= self.chunk_size:
            raise ValueError("overlap_size must be smaller than chunk_size")
        return self
