"""Pydantic schema for documents in the assets collection (uploaded files)."""
from datetime import datetime, timezone
from typing import Optional, Any
from bson.objectid import ObjectId
from pymongo import ASCENDING
from pydantic import BaseModel, Field , ConfigDict


class Asset(BaseModel):
    """
    Purpose: One stored file of a project (name on disk, type, size, upload time).
    """
    id: Optional[ObjectId] = Field(default=None, alias="_id")
    asset_project_id: ObjectId
    asset_type: str = Field(..., min_length=1)
    asset_name: str = Field(..., min_length=1)
    asset_size: Optional[int] = Field(default=None, ge=0)
    asset_config: Optional[dict[str, Any]] = Field(default=None)
    asset_pushed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    
    
    model_config = ConfigDict(arbitrary_types_allowed=True, populate_by_name=True)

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
                    ("asset_project_id", ASCENDING)
                ],
                "name" : "asset_project_id_index_1",
                "unique" : False
                
            },
            {
                "key" : [
                    ("asset_project_id", ASCENDING),
                    ("asset_name", ASCENDING)
                ],
                "name" : "asset_project_id_name_index_1",
                "unique" : True
                            
            },
            
            
        ]