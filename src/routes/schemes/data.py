"""Request body schemas for the data router."""
from pydantic import BaseModel, Field, model_validator

from src.helpers.Constants import DEFAULT_CHUNK_SIZE, DEFAULT_OVERLAP_SIZE, LAW_TEXT_MAX_LENGTH, MAX_FILE_ID_LENGTH
from src.models.enums.ChunkingMethodEnum import ChunkingMethodEnum


class ProcessRequest(BaseModel):
    """
    Purpose: Body of POST /process - which stored file to chunk (all project files when file_id is empty) and how.
    """

    # Optional like the course: without it every file of the project is processed.
    file_id : str | None = Field(default=None, max_length=MAX_FILE_ID_LENGTH)
    chunk_size : int = Field(default=DEFAULT_CHUNK_SIZE, gt=0)
    overlap_size : int = Field(default=DEFAULT_OVERLAP_SIZE, ge=0)
    do_reset : int = 0
    # "article" splits a law file by its article headings; it needs file_id and the three law fields.
    chunking_method : ChunkingMethodEnum = ChunkingMethodEnum.CHARACTER
    law_name : str | None = Field(default=None, min_length=1, max_length=LAW_TEXT_MAX_LENGTH)
    law_number : str | None = Field(default=None, min_length=1, max_length=LAW_TEXT_MAX_LENGTH)
    law_year : int | None = Field(default=None, gt=0)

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

    @model_validator(mode="after")
    def validate_article_chunking_fields(self) -> "ProcessRequest":
        """
        Purpose: Article chunking needs one file and the law it is (so the metadata is right for that file).
        Returns:
            The validated request.
        Raises:
            ValueError: if chunking_method is "article" and file_id, law_name, law_number or law_year is missing.
        """
        if self.chunking_method != ChunkingMethodEnum.ARTICLE:
            return self
        missing = [name for name in ("file_id", "law_name", "law_number", "law_year") if not getattr(self, name)]
        if missing:
            raise ValueError(f"chunking_method 'article' needs: {', '.join(missing)}")
        return self
