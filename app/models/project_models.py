"""Project repository: CRUD for the projects collection."""
from motor.motor_asyncio import AsyncIOMotorDatabase

from .base_data_model import base_data_model
from .db_schemes.project import Project
from .enums.data_base_enums import data_base_enums

class project_model(base_data_model):
    """
    Purpose: Data access for projects (collection "projects").
    """
    def __init__(self, db_client: AsyncIOMotorDatabase) -> None:
        """
        Purpose: Bind the projects collection.
        Args:
            db_client: Mongo database handle.
        """
        super().__init__(db_client=db_client)
        self.collection = self.db_client[data_base_enums.COLLECTION_PROJECT_NAME.value]
    
    @classmethod    
    async def create_instance(cls, db_client: AsyncIOMotorDatabase) -> "project_model":
        """
        Purpose: Async factory - build the model and make sure its collection and indexes exist.
        Args:
            db_client: Mongo database handle.
        Returns:
            Ready-to-use model instance.
        """
        instance = cls(db_client)
        await instance.init_collection()
        return instance
        
        
    async def init_collection(self) -> None:
        """
        Purpose: Create the collection's indexes the first time the collection is seen.
        Returns:
            None. Existing collections are left untouched.
        """
        all_collection = await self.db_client.list_collection_names()
        if data_base_enums.COLLECTION_PROJECT_NAME.value not in all_collection:
            self.collection = self.db_client[data_base_enums.COLLECTION_PROJECT_NAME.value]
            indexes = Project.get_index()
            for index in indexes:
                await self.collection.create_index(
                    index["key"], 
                    name = index["name"],
                    unique = index["unique"]
                )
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
