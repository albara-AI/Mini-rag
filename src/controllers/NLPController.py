from typing import Any  # 🔧 added for the return type hints

from .BaseController import BaseController
from src.models.db_schemes.project import Project
from src.stores.llm.LLMInterface import LLMInterface  # 🔧 added for the type hints
from src.stores.vectordb.VectorDBInterface import VectorDBInterface  # 🔧 added for the type hints
from typing import List
from ..models.db_schemes.data_chunk import DataChunk
from ..stores.llm.LLMEnums import DocumentTypeEnum



# 🔧 two blank lines before the class (PEP 8)
class NLPController(BaseController):

    # 🔧 added type hints and return type; removed the space before ") :"
    def __init__(
        self,
        vectordb_client: VectorDBInterface,
        embedding_client: LLMInterface,
        generation_client: LLMInterface,
    ) -> None:
        super().__init__()

        self.vectordb_client = vectordb_client
        self.embedding_client = embedding_client
        self.generation_client = generation_client

    # 🔧 removed the space before "(", added return type, dropped the useless .strip()
    def create_collection_name(self, project_id: str) -> str:
        return f"collection_{project_id}"

    # 🔧 added return type; "project_id= " -> "project_id="
    def reset_vector_db_collection(self, project: Project) -> Any:
        collection_name = self.create_collection_name(
            project_id=project.project_id
        )
        # ❌ the delete result is discarded: the caller cannot tell whether it worked
        self.vectordb_client.delete_collection(collection_name=collection_name)

    # 🔧 renamed get_vecotor_db_collection_info -> get_vector_db_collection_info (typo, no callers yet)
    # 🔧 added return type; "project_id= " -> "project_id="
    def get_vector_db_collection_info(self, project: Project) -> Any:
        collection_name = self.create_collection_name(
            project_id=project.project_id
        )
        # ❌ the info is fetched but never returned, so this method always returns None
        self.vectordb_client.get_collection_info(collection_name=collection_name)


    def index_into_vector_db(self, project: Project, chunks: list[DataChunk],
                                    do_reset: bool = False):
        # step 1: get collection name 
        collection_name = self.create_collection_name(
                    project_id=project.project_id
                )
        # step 2: manage items
        texts = [c.chunk_text for c in chunks]
        
        metadata = [c.chunk_metadata for c in chunks]
        
        vector = [
            self.embedding_client.embed_text(text=text,
                                             document_type=DocumentTypeEnum.DOCUMENT.value)
            
            for text in texts
        ]
        
        
        # step 3: create collection if not exist
        embedding_size = self.app_settings.EMBEDDING_MODEL_SIZE
        if embedding_size is None:
            return False
        
        _ = self.vectordb_client.create_collection(
            collection_name=collection_name,
            embedding_size=embedding_size,
            do_reset=do_reset
        )
        # step 4: inster into vector db
        
        _ = self.vectordb_client.insert_many(
            collection_name=collection_name,
            texts=texts,
            metadata=metadata,
            vectors=vector
        )