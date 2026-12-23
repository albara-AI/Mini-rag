"""Abstract contract every vector database provider must implement."""

from abc import ABC, abstractmethod
from typing import Any, List

from src.models.db_schemes import RetrievedDocument


class VectorDBInterface(ABC):
    """
    Purpose: Define the common operations a vector DB provider exposes,
             so the rest of the app can swap providers without code changes.
    """

    @abstractmethod
    def connect(self):
        """
        Purpose: Open the connection to the vector database.
        """
        pass

    @abstractmethod
    def disconnect(self):
        """
        Purpose: Close the connection and release its resources.
        """
        pass

    @abstractmethod
    def is_collection_existed(self, collection_name: str) -> bool:
        """
        Purpose: Check whether a collection exists.
        Args:
            collection_name: name of the collection to check.
        Returns:
            True if the collection exists, otherwise False.
        """
        pass

    @abstractmethod
    def list_all_collections(self) -> List:
        """
        Purpose: List every collection in the database.
        Returns:
            List of collection descriptions.
        """
        pass

    @abstractmethod
    def get_collection_info(self, collection_name: str) -> Any:
        """
        Purpose: Get the configuration and stats of one collection.
        Args:
            collection_name: name of the collection.
        Returns:
            Provider-specific collection info.
        """
        pass

    @abstractmethod
    def delete_collection(self, collection_name: str):
        """
        Purpose: Delete a collection if it exists.
        Args:
            collection_name: name of the collection to delete.
        """
        pass

    @abstractmethod
    def create_collection(self, collection_name: str, embedding_size: int, do_reset: bool = False):
        """
        Purpose: Create a collection for vectors of a fixed size.
        Args:
            collection_name: name of the new collection.
            embedding_size: dimension of the vectors it will store.
            do_reset: drop the collection first if it already exists.
        Returns:
            True if a collection was created, False if it already existed.
        """
        pass

    @abstractmethod
    def insert_one(self, collection_name: str, text: str, vector: list,
                   metadata: dict | None = None, record_id: str | None = None):
        """
        Purpose: Insert a single text with its vector.
        Args:
            collection_name: target collection.
            text: the original text chunk.
            vector: embedding of the text.
            metadata: extra data stored next to the text.
            record_id: point id; generated when omitted.
        Returns:
            True on success, otherwise False.
        """
        pass

    @abstractmethod
    def insert_many(self, collection_name: str, texts: list, vectors: list,
                    metadata: list | None = None, record_ids: list | None = None,
                    batch_size: int = 50):
        """
        Purpose: Insert many texts with their vectors in batches.
        Args:
            collection_name: target collection.
            texts: the original text chunks.
            vectors: one embedding per text.
            metadata: one metadata dict per text.
            record_ids: one point id per text; generated when omitted.
            batch_size: how many points to send per request.
        Returns:
            True on success, otherwise False.
        """
        pass

    @abstractmethod
    def search_by_vector(self, collection_name: str, vector: list, limit: int = 5) -> List[RetrievedDocument]:
        """
        Purpose: Find the stored chunks closest to a query vector.
        Args:
            collection_name: collection to search.
            vector: query embedding.
            limit: maximum number of results.
        Returns:
            RetrievedDocument (text, score) per hit, best match first; an empty list when nothing matches.
        """
        pass
