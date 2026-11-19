from pydantic import BaseModel
from typing import Optional

class process_request(BaseModel):
    file_id : str
    chunck_size : int = 100
    overlap_size : int = 20
    do_reset : int = 0