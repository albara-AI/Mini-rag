"""Chunk repository: bulk insert and delete for the chunks collection."""
from app.models.db_schemes.data_chunk import DataChunk
from app.models.enums.data_base_enums import data_base_enums
from app.models.base_data_model import base_data_model
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson.objectid import ObjectId
from pymongo import InsertOne

from app.helpers.constants import CHUNK_INSERT_BATCH_SIZE


class ChunkModel(base_data_model):
    """
    Purpose: Data access for text chunks (collection "chunks").
    """
    def __init__(self, db_client : AsyncIOMotorDatabase) -> None:
        """
        Purpose: Bind the chunks collection.
        Args:
            db_client: Mongo database handle.
        """
        super().__init__(db_client=db_client)
        self.collection = self.db_client[data_base_enums.COLLECTION_CHUNK_NAME.value]
    
    @classmethod    
    async def create_instance(cls, db_client: AsyncIOMotorDatabase) -> "ChunkModel":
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
        if data_base_enums.COLLECTION_CHUNK_NAME.value not in all_collection:
            self.collection = self.db_client[data_base_enums.COLLECTION_CHUNK_NAME.value]
            indexes = DataChunk.get_index()
            for index in indexes:
                await self.collection.create_index(
                    index["key"],
                    name = index["name"],
                    unique = index["unique"]
                )

    async def insert_many_chunks(self, chunks: list[DataChunk], batch_size: int = CHUNK_INSERT_BATCH_SIZE) -> int:
        """
        Purpose: Insert chunks in bulk batches.
        Args:
            chunks: DataChunk objects to store.
            batch_size: chunks per bulk_write call.
        Returns:
            Number of chunks received (all are written).
        """
        # Batches keep each bulk_write request small for large files.
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i:i + batch_size]
            operations = [
                # exclude_unset leaves out the unset _id so Mongo generates one per chunk.
                InsertOne(chunk.model_dump(by_alias=True, exclude_unset=True))
                for chunk in batch
            ]
            await self.collection.bulk_write(operations)
        return len(chunks)
    
    async def delete_chunks_by_project_id(self, project_id : ObjectId) -> int:
        """
        Purpose: Delete every chunk of one project.
        Args:
            project_id: Mongo id of the project.
        Returns:
            Number of deleted chunks.
        """
        result = await self.collection.delete_many({
            "chunk_project_id" : project_id
        })
        
        return result.deleted_count