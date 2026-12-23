"""Pydantic schema for documents in the chunks collection."""
from typing import Any, Optional

from bson.objectid import ObjectId
from pymongo import ASCENDING
from pydantic import BaseModel, ConfigDict, Field


class DataChunk(BaseModel):
    """
    Purpose: One text chunk of a processed file, ordered within its project.
    """
    model_config = ConfigDict(arbitrary_types_allowed=True, populate_by_name=True)

    id: Optional[ObjectId] = Field(default=None, alias="_id")
    chunk_text: str = Field(..., min_length=1)
    chunk_metadata: dict
    chunk_order: int = Field(..., gt=0)
    chunk_project_id: ObjectId
    # Optional so chunks stored before it existed still load; /process always sets it for new chunks.
    chunk_asset_id: Optional[ObjectId] = None
    
    
    @classmethod
    def get_index(cls) -> list[dict[str, Any]]:
        
        """
        Purpose: Describe the Mongo indexes for this collection (names must stay stable).
        Returns:
            List of {"key": [(field, direction)], "name": str, "unique": bool}.
        """
        return[
            {
                "key" : [
                    ("chunk_project_id", ASCENDING)
                ],
                "name" : "chunk_project_id_index_1",
                "unique" : False  
                
            }
            
        ]


class RetrievedDocument(BaseModel):
    """
    Purpose: One vector DB search hit: the stored chunk text and its similarity score (not saved in Mongo).
    """
    text: str
    score: float
