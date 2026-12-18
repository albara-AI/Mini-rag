from pydantic import BaseModel, Field, model_validator

from src.helpers.Constants import DEFAULT_CHUNK_SIZE, DEFAULT_OVERLAP_SIZE, MAX_FILE_ID_LENGTH

class PushRequest(BaseModel):
    do_reset : int = 0