"""Base repository shared by all Mongo models: collection binding and index setup."""
from typing import Any, ClassVar, Protocol, TypeVar

from motor.motor_asyncio import AsyncIOMotorDatabase


class IndexedSchema(Protocol):
    """
    Purpose: Shape of a DB schema class that declares its Mongo indexes.
    """

    @classmethod
    def get_index(cls) -> list[dict[str, Any]]:
        """
        Purpose: Return the index definitions for the collection.
        Returns:
            List of {"key", "name", "unique"} dicts.
        """
        ...


ModelT = TypeVar("ModelT", bound="base_data_model")


class base_data_model:
    """
    Purpose: Parent of all repositories; binds the subclass collection and creates its indexes.
    Subclasses set collection_name and schema_class.
    """

    collection_name: ClassVar[str]
    schema_class: ClassVar[type[IndexedSchema]]

    def __init__(self, db_client: AsyncIOMotorDatabase) -> None:
        """
        Purpose: Keep the database handle and bind the subclass collection.
        Args:
            db_client: Mongo database handle (Motor or mongomock in tests).
        """
        self.db_client = db_client
        self.collection = self.db_client[self.collection_name]

    @classmethod
    async def create_instance(cls: type[ModelT], db_client: AsyncIOMotorDatabase) -> ModelT:
        """
        Purpose: Async factory - build the model and make sure its collection and indexes exist.
        Args:
            db_client: Mongo database handle.
        Returns:
            Ready-to-use model instance of the calling subclass.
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
        existing_collections = await self.db_client.list_collection_names()
        if self.collection_name in existing_collections:
            return
        for index in self.schema_class.get_index():
            await self.collection.create_index(index["key"], name=index["name"], unique=index["unique"])
