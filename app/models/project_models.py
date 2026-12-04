"""Project repository: CRUD for the projects collection."""
from .base_data_model import base_data_model
from .db_schemes.project import Project
from .enums.data_base_enums import data_base_enums

class project_model(base_data_model):
    """
    Purpose: Data access for projects (collection "projects").
    """
    collection_name = data_base_enums.COLLECTION_PROJECT_NAME.value
    schema_class = Project

    async def create_project(self, project: Project) -> Project:
        """
        Purpose: Insert a project document.
        Args:
            project: project to store (id is ignored).
        Returns:
            The same project with its new Mongo id set.
        """
        result = await self.collection.insert_one(
            # exclude_none drops the empty _id so Mongo generates one.
            project.model_dump(by_alias=True, exclude_none=True)
        )
        project.id = result.inserted_id
        return project
    
    async def get_project_or_create_one(self, project_id : str) -> Project:
        """
        Purpose: Fetch a project by its public id, creating it when missing.
        Args:
            project_id: alphanumeric public project id.
        Returns:
            The stored Project (with id).
        Raises:
            pydantic.ValidationError: if project_id is not alphanumeric.
        """
        record = await self.collection.find_one (
            {"project_id" : project_id}
        )
        
        if record is None:
            project = Project(project_id=project_id)
            project = await self.create_project(project=project)
            
            return project
        return Project(**record)
