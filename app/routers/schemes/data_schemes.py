"""Request body schemas for the data router."""
from pydantic import BaseModel, Field, model_validator

from app.helpers.constants import DEFAULT_CHUNK_SIZE, DEFAULT_OVERLAP_SIZE, MAX_FILE_ID_LENGTH


class process_request(BaseModel):
    """
    Purpose: Body of POST /process - which stored file to chunk and how.
    """

    file_id : str = Field(..., max_length=MAX_FILE_ID_LENGTH)
    chunck_size : int = Field(default=DEFAULT_CHUNK_SIZE, gt=0)
    overlap_size : int = Field(default=DEFAULT_OVERLAP_SIZE, ge=0)
    do_reset : int = 0

    @model_validator(mode="after")
    def validate_overlap_smaller_than_chunk(self) -> "process_request":
        """
        Purpose: Reject overlap values the text splitter cannot use.
        Returns:
            The validated request.
        Raises:
            ValueError: if overlap_size is not smaller than chunck_size.
        """
        if self.overlap_size >= self.chunck_size:
            raise ValueError("overlap_size must be smaller than chunck_size")
        return self
