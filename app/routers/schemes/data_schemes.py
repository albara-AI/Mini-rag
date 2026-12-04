"""Request body schemas for the data router."""
from pydantic import BaseModel, Field, model_validator

MAX_FILE_ID_LENGTH = 255


class process_request(BaseModel):
    """
    Purpose: Body of POST /process - which stored file to chunk and how.
    """

    file_id : str = Field(..., max_length=MAX_FILE_ID_LENGTH)
    chunck_size : int = Field(default=100, gt=0)
    overlap_size : int = Field(default=20, ge=0)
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
