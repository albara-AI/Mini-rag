"""Qdrant implementation of the vector DB interface (local, file-based mode)."""

import logging
import uuid
from typing import List

from qdrant_client import models, QdrantClient

from src.models.db_schemes import RetrievedDocument

from ..VectorDBInterface import VectorDBInterface
from ..VectorDBEnums import DistanceMethodEnums


class QdrantDBProvider(VectorDBInterface):
    """
    Purpose: Store and search text embeddings in a local Qdrant database.
    """

    def __init__(self, db_path: str, distance_method: str | None):
        """
        Purpose: Prepare the provider without opening the connection yet.
        Args:
            db_path: folder where Qdrant keeps its local files.
            distance_method: one of DistanceMethodEnums values ("cosine", "dot"); None is rejected.
        Raises:
            ValueError: if distance_method is not supported.
        """
        self.client: QdrantClient | None = None
        self.db_path = db_path
        self.logger = logging.getLogger(__name__)

        if distance_method == DistanceMethodEnums.COSINE.value:
            self.distance_method = models.Distance.COSINE
        elif distance_method == DistanceMethodEnums.DOT.value:
            self.distance_method = models.Distance.DOT
        else:
            # Fail early: a None distance would only break later inside create_collection.
            raise ValueError(f"Unsupported distance method: {distance_method}")

    def connect(self):
        """
        Purpose: Open the local Qdrant database at db_path.
        """
        self.client = QdrantClient(path=self.db_path)

    def disconnect(self):
        """
        Purpose: Close the client so the local DB folder lock is released.
        """
        if self.client is not None:
            self.client.close()
        self.client = None

    def _get_client(self) -> QdrantClient:
        """
        Purpose: Return the open client, failing clearly when connect() was not called.
        Returns:
            The connected QdrantClient.
        Raises:
            RuntimeError: if the provider is not connected.
        """
        if self.client is None:
            raise RuntimeError("QdrantDBProvider is not connected; call connect() first")
        return self.client

    def is_collection_existed(self, collection_name: str) -> bool:
        """
        Purpose: Check whether a collection exists.
        Args:
            collection_name: name of the collection to check.
        Returns:
            True if the collection exists, otherwise False.
        """
        return self._get_client().collection_exists(collection_name=collection_name)

    def list_all_collections(self) -> List:
        """
        Purpose: List every collection in the database.
        Returns:
            List of CollectionDescription objects (each has a .name).
        """
        return self._get_client().get_collections().collections

    def get_collection_info(self, collection_name: str) -> models.CollectionInfo:
        """
        Purpose: Get the configuration and stats of one collection.
        Args:
            collection_name: name of the collection.
        Returns:
            Qdrant CollectionInfo for the collection.
        """
        return self._get_client().get_collection(collection_name=collection_name)

    def delete_collection(self, collection_name: str):
        """
        Purpose: Delete a collection if it exists.
        Args:
            collection_name: name of the collection to delete.
        Returns:
            True if it was deleted, None if it did not exist.
        """
        if self.is_collection_existed(collection_name):
            return self._get_client().delete_collection(collection_name=collection_name)

    def create_collection(self, collection_name: str,
                          embedding_size: int,
                          do_reset: bool = False):
        """
        Purpose: Create a collection for vectors of a fixed size.
        Args:
            collection_name: name of the new collection.
            embedding_size: dimension of the vectors it will store.
            do_reset: drop the collection first if it already exists.
        Returns:
            True if a collection was created, False if it already existed.
        """
        if do_reset:
            _ = self.delete_collection(collection_name=collection_name)

        if not self.is_collection_existed(collection_name):
            _ = self._get_client().create_collection(
                collection_name=collection_name,
                vectors_config=models.VectorParams(
                    size=embedding_size,
                    distance=self.distance_method
                )
            )
            return True

        return False

    def insert_one(self, collection_name: str, text: str, vector: list,
                   metadata: dict | None = None,
                   record_id: str | None = None):
        """
        Purpose: Insert a single text with its vector.
        Args:
            collection_name: target collection.
            text: the original text chunk.
            vector: embedding of the text.
            metadata: extra data stored next to the text.
            record_id: point id (unsigned int or UUID string); a UUID is generated when omitted.
        Returns:
            True on success, otherwise False.
        """
        if not self.is_collection_existed(collection_name):
            self.logger.error(f"Can not insert new record to non-existed collection: {collection_name}")
            return False

        try:
            _ = self._get_client().upload_points(
                collection_name=collection_name,
                points=[
                    models.PointStruct(
                        id=record_id if record_id is not None else str(uuid.uuid4()),
                        vector=vector,
                        payload={"text": text, "metadata": metadata}
                    )
                ]
            )
        except Exception as e:
            self.logger.error(f"Error while inserting record: {e}")
            return False

        return True

    def insert_many(self, collection_name: str, texts: list,
                    vectors: list, metadata: list | None = None,
                    record_ids: list | None = None, batch_size: int = 50):
        """
        Purpose: Insert many texts with their vectors in batches.
        Args:
            collection_name: target collection.
            texts: the original text chunks.
            vectors: one embedding per text.
            metadata: one metadata dict per text.
            record_ids: one point id per text; UUIDs are generated when omitted.
            batch_size: how many points to send per request.
        Returns:
            True on success, otherwise False.
        """
        if not self.is_collection_existed(collection_name):
            self.logger.error(f"Can not insert new records to non-existed collection: {collection_name}")
            return False

        if metadata is None:
            metadata = [None] * len(texts)

        if record_ids is None:
            record_ids = [str(uuid.uuid4()) for _ in texts]

        # Mismatched lists would silently pair a text with the wrong vector.
        if not (len(texts) == len(vectors) == len(metadata) == len(record_ids)):
            self.logger.error("texts, vectors, metadata and record_ids must have the same length")
            return False

        for i in range(0, len(texts), batch_size):
            batch_end = i + batch_size

            batch_points = [
                models.PointStruct(
                    id=record_ids[x],
                    vector=vectors[x],
                    payload={"text": texts[x], "metadata": metadata[x]}
                )
                for x in range(i, min(batch_end, len(texts)))
            ]

            try:
                _ = self._get_client().upload_points(
                    collection_name=collection_name,
                    points=batch_points,
                )
            except Exception as e:
                self.logger.error(f"Error while inserting batch: {e}")
                return False

        return True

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
        points = self._get_client().query_points(
            collection_name=collection_name,
            query=vector,
            limit=limit
        ).points

        return [
            RetrievedDocument(text=(point.payload or {}).get("text", ""), score=point.score)
            for point in points
        ]
