"""Chunk repository: bulk insert and delete for the chunks collection."""
from src.models.db_schemes.data_chunk import DataChunk
from src.models.enums.DataBaseEnum import DataBaseEnum
from src.models.BaseDataModel import BaseDataModel
from bson.objectid import ObjectId
from pymongo import InsertOne

from src.helpers.Constants import CHUNK_INSERT_BATCH_SIZE


class ChunkModel(BaseDataModel):
    """
    Purpose: Data access for text chunks (collection "chunks").
    """
    collection_name = DataBaseEnum.COLLECTION_CHUNK_NAME.value
    schema_class = DataChunk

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
    
    async def get_project_chunks(self, project_id: ObjectId, page_no: int = 1,
                                 page_size: int = 50) -> list[DataChunk]:
        """
        Purpose: Read one page of a project's chunks (no sort, like the course).
        Args:
            project_id: Mongo id of the project.
            page_no: page number, starting from 1.
            page_size: chunks per page.
        Returns:
            The page's chunks; an empty list after the last page.
        """
        records = await self.collection.find({
            "chunk_project_id": project_id
        }).skip(
            (page_no - 1) * page_size
        ).limit(page_size).to_list(length=None)

        return [
            DataChunk(**record)
            for record in records
        ]
