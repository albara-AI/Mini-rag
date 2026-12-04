"""Pydantic schema for documents in the projects collection."""
from typing import Any, Optional

from bson.objectid import ObjectId
from pymongo import ASCENDING
from pydantic import BaseModel, ConfigDict, Field, field_validator


class Project(BaseModel):
    """
    Purpose: A project; project_id is the public alphanumeric id, id is the Mongo _id.
    """
    model_config = ConfigDict(arbitrary_types_allowed=True, populate_by_name=True)

    id: Optional[ObjectId] = Field(default=None, alias="_id")
    project_id: str = Field(..., min_length=1)

    @field_validator("project_id")
    @classmethod
    def validate_project_id(cls, value: str) -> str:
        """
        Purpose: Allow only alphanumeric project ids (Unicode letters and digits).
        Args:
            value: candidate project_id.
        Returns:
            The same value when valid.
        Raises:
            ValueError: when the id contains any non alphanumeric character.
        """
        if not value.isalnum():
            raise ValueError("project_id must be alphanumeric")
        return value
    
    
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
                    ("project_id", ASCENDING)
                ],
                "name" : "project_id_index_1",
                "unique" : True
                
            }
            
        ]