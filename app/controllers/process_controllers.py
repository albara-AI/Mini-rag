"""Process controller: load a project's stored file, split it into chunks and store them."""
from dataclasses import dataclass
from typing import cast

from .base_controllers import base_controllers
from .project_controllers import project_controllers
from app.helpers.config import Settings
import os 
from langchain_community.document_loaders import TextLoader
from langchain_community.document_loaders import PyMuPDFLoader    
from app.models import procces_enums
from app.helpers.constants import DEFAULT_CHUNK_SIZE, DEFAULT_OVERLAP_SIZE, RESET_CHUNKS_FLAG, TEXT_FILE_ENCODING
from app.models import responses_signal
from app.models.chunk_model import ChunkModel
from app.models.db_schemes.data_chunk import DataChunk
from app.models.project_models import project_model
from bson.objectid import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


@dataclass
class ProcessOptions:
    """
    Purpose: What to process and how, independent of the HTTP request schema.
    """

    file_id: str
    chunk_size: int = DEFAULT_CHUNK_SIZE
    overlap_size: int = DEFAULT_OVERLAP_SIZE
    do_reset: int = 0


@dataclass
class ProcessResult:
    """
    Purpose: Outcome of processing, independent of HTTP (the router maps it to a response).
    """

    is_success: bool
    signal: str
    inserted_chunks: int | None = None


class process_controllers(base_controllers):
    """
    Purpose: Business logic to read one project's files and chunk their text.
    """
    def __init__(
        self,
        project_id : str,
        settings: Settings | None = None,
        project_controller: project_controllers | None = None,
    ) -> None:
        """
        Purpose: Resolve (and create if needed) the project folder.
        Args:
            project_id: validated project id.
            settings: injected settings; defaults to the cached get_settings().
            project_controller: helper that resolves project folders; a new one by default.
        """
        super().__init__(settings=settings)
        self.project_id = project_id
        project_controller = project_controller or project_controllers(settings=self.app_settings)
        self.project_path = project_controller.get_project_path(project_id=project_id)
        
        
    def get_file_extention(self, file_id : str) -> str:
        """
        Purpose: Return the last extension of a file name.
        Args:
            file_id: stored file name.
        Returns:
            Extension including the dot (".txt"), or "" when there is none.
        """
        return os.path.splitext(file_id)[-1]
    
    def is_safe_file_id(self, file_id: str) -> bool:
        """
        Purpose: Check that file_id names a file directly inside this project's folder.
        Args:
            file_id: file name sent by the client.
        Returns:
            True if file_id is a plain name that resolves inside project_path, otherwise False.
        """
        # Reject any separator so "../x", "/etc/x" and Windows-style "..\\x" can never leave the folder.
        if "\\" in file_id or os.path.basename(file_id) != file_id:
            return False
        project_root = os.path.realpath(self.project_path)
        resolved_path = os.path.realpath(os.path.join(project_root, file_id))
        return os.path.dirname(resolved_path) == project_root

    def get_file_lodder(self, file_id :str) -> TextLoader | PyMuPDFLoader | None:
        """
        Purpose: Pick the LangChain loader for a stored file.
        Args:
            file_id: stored file name inside the project folder.
        Returns:
            TextLoader for .txt, PyMuPDFLoader for .pdf, or None for unsafe ids and unsupported types.
        Raises:
            ValueError: from PyMuPDFLoader when the PDF path does not exist.
        """
        if not self.is_safe_file_id(file_id=file_id):
            return None

        file_ex = self.get_file_extention(file_id = file_id)
        file_path = os.path.join(
            self.project_path,
            file_id
        )
        
        if file_ex == procces_enums.TXT.value:
            # utf-8 is required so Arabic and mixed Arabic/English text files decode correctly.
            return TextLoader(file_path, encoding=TEXT_FILE_ENCODING)
        if file_ex == procces_enums.PDF.value:
            return PyMuPDFLoader(file_path)
        
        return None
    
    def get_file_content(self, file_id : str) -> list[Document] | None:
        """
        Purpose: Load a stored file into LangChain documents.
        Args:
            file_id: stored file name inside the project folder.
        Returns:
            List of documents, or None when no loader applies.
        Raises:
            Exception: loader errors (e.g. missing .txt file) propagate to the caller.
        """
        loader = self.get_file_lodder(file_id)
        
        if loader is None:
            return None
        return loader.load()
    
    def process_file_contents(self, file_content : list[Document], file_id : str,
                              chunk_size : int=DEFAULT_CHUNK_SIZE, overlap_size : int=DEFAULT_OVERLAP_SIZE) -> list[Document]:
        """
        Purpose: Split loaded documents into overlapping text chunks.
        Args:
            file_content: documents returned by get_file_content.
            file_id: stored file name (kept for the caller's context).
            chunk_size: max characters per chunk.
            overlap_size: characters shared between consecutive chunks.
        Returns:
            List of chunk documents, each keeping its source metadata.
        Raises:
            ValueError: when overlap_size is larger than chunk_size.
        """
        text_spliter = RecursiveCharacterTextSplitter(
            chunk_size = chunk_size,
            chunk_overlap = overlap_size,
            length_function = len, 
        )
        file_content_text = [
            rec.page_content
            for rec in file_content
        ]
        file_content_metadata = [
            rec.metadata
            for rec in file_content
        ]
        
        chunk = text_spliter.create_documents(
            file_content_text,
            metadatas= file_content_metadata
        )
        return chunk

    async def process_project_file(self, db_client: AsyncIOMotorDatabase, options: ProcessOptions) -> ProcessResult:
        """
        Purpose: Full process use case - ensure the project, chunk one stored file and save the chunks.
        Args:
            db_client: Mongo database handle.
            options: file id, chunk sizes and reset flag.
        Returns:
            ProcessResult with the inserted chunk count, or is_success False with "processing failed".
        Raises:
            Exception: loader errors for missing files propagate (the API answers 500, as before).
        """
        project_repository = await project_model.create_instance(db_client=db_client)
        project = await project_repository.get_project_or_create_one(project_id=self.project_id)

        file_content = self.get_file_content(file_id=options.file_id)
        if file_content is None:
            return ProcessResult(is_success=False, signal=responses_signal.PROCESSING_FAILED.value)

        file_chunks = self.process_file_contents(
            file_content=file_content,
            file_id=options.file_id,
            chunk_size=options.chunk_size,
            overlap_size=options.overlap_size,
        )
        chunk_repository = await ChunkModel.create_instance(db_client=db_client)
        if not file_chunks:
            return ProcessResult(is_success=False, signal=responses_signal.PROCESSING_FAILED.value)

        project_object_id = cast(ObjectId, project.id)
        # do_reset is an int flag in the API (0/1), so only the exact value 1 clears old chunks.
        if options.do_reset == RESET_CHUNKS_FLAG:
            await chunk_repository.delete_chunks_by_project_id(project_id=project_object_id)

        inserted_chunks = await chunk_repository.insert_many_chunks(
            chunks=self.build_chunk_records(file_chunks=file_chunks, project_object_id=project_object_id)
        )
        return ProcessResult(
            is_success=True, signal=responses_signal.PROCESSING_SUCCESS.value, inserted_chunks=inserted_chunks
        )

    def build_chunk_records(self, file_chunks: list[Document], project_object_id: ObjectId) -> list[DataChunk]:
        """
        Purpose: Turn splitter output into DataChunk records numbered from 1.
        Args:
            file_chunks: chunks returned by process_file_contents.
            project_object_id: Mongo id of the owning project.
        Returns:
            DataChunk list in the same order as file_chunks.
        """
        return [
            DataChunk(
                chunk_text=chunk.page_content,
                chunk_metadata=chunk.metadata,
                chunk_order=order,
                chunk_project_id=project_object_id,
            )
            for order, chunk in enumerate(file_chunks, start=1)
        ]
