"""Process controller: load a project's stored file, split it into chunks and store them."""
from dataclasses import dataclass
from typing import Any, cast

from .BaseController import BaseController
from .LawArticleChunker import LawArticleChunker, LawChunkingResult, LawInfo
from .ProjectController import ProjectController
from src.helpers.config import Settings
import logging
import os
from langchain_community.document_loaders import TextLoader
from langchain_community.document_loaders import PyMuPDFLoader    
from src.models import ProcessingEnum
from src.helpers.Constants import (
    DEFAULT_CHUNK_SIZE, DEFAULT_OVERLAP_SIZE, EMBEDDING_MAX_CHARACTERS, LOGGER_NAME, RESET_CHUNKS_FLAG,
    TEXT_FILE_ENCODING,
)
from src.models.enums.ChunkingMethodEnum import ChunkingMethodEnum
from src.models import ResponseSignal
from src.models.AssetModel import AssetModel
from src.models.ChunkModel import ChunkModel
from src.models.db_schemes.data_chunk import DataChunk
from src.models.enums.AssetTypeEnum import AssetTypeEnum
from src.models.ProjectModel import ProjectModel
from bson.objectid import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

logger = logging.getLogger(LOGGER_NAME)


@dataclass
class ProcessOptions:
    """
    Purpose: What to process and how, independent of the HTTP request schema.
    file_id None means every file asset of the project. law is set only for the article method.
    """

    file_id: str | None = None
    chunk_size: int = DEFAULT_CHUNK_SIZE
    overlap_size: int = DEFAULT_OVERLAP_SIZE
    do_reset: int = 0
    chunking_method: ChunkingMethodEnum = ChunkingMethodEnum.CHARACTER
    law: LawInfo | None = None


@dataclass
class ProcessResult:
    """
    Purpose: Outcome of processing, independent of HTTP (the router maps it to a response).
    """

    is_success: bool
    signal: str
    inserted_chunks: int | None = None
    processed_files: int | None = None
    report: dict[str, Any] | None = None


@dataclass
class FilesChunks:
    """
    Purpose: Chunk records of all processed files, or the reason chunking failed.
    """

    records: list[DataChunk]
    processed_files: int = 0
    failure_signal: str | None = None
    report: dict[str, Any] | None = None


class ProcessController(BaseController):
    """
    Purpose: Business logic to read one project's files and chunk their text.
    """
    def __init__(
        self,
        project_id : str,
        settings: Settings | None = None,
        project_controller: ProjectController | None = None,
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
        project_controller = project_controller or ProjectController(settings=self.app_settings)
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
            TextLoader for .txt, PyMuPDFLoader for .pdf, or None for unsafe ids, missing files
            and unsupported types (like the course, the caller skips them).
        """
        if not self.is_safe_file_id(file_id=file_id):
            return None

        file_ex = self.get_file_extention(file_id = file_id)
        file_path = os.path.join(
            self.project_path,
            file_id
        )

        if not os.path.exists(file_path):
            return None

        if file_ex == ProcessingEnum.TXT.value:
            # utf-8 is required so Arabic and mixed Arabic/English text files decode correctly.
            return TextLoader(file_path, encoding=TEXT_FILE_ENCODING)
        if file_ex == ProcessingEnum.PDF.value:
            return PyMuPDFLoader(file_path)
        
        return None
    
    def get_file_content(self, file_id : str) -> list[Document] | None:
        """
        Purpose: Load a stored file into LangChain documents.
        Args:
            file_id: stored file name inside the project folder.
        Returns:
            List of documents, or None when no loader applies (unsafe, missing or unsupported file).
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
        Purpose: Full process use case like the course - pick the project's file(s), chunk them and save the chunks.
        Args:
            db_client: Mongo database handle.
            options: file id (None = all project files), chunk sizes and reset flag.
        Returns:
            ProcessResult with inserted_chunks and processed_files, or is_success False with
            no_file_found_with_this_id, not_found_files or processing_failed.
        """
        project_repository = await ProjectModel.create_instance(db_client=db_client)
        project = await project_repository.get_project_or_create_one(project_id=self.project_id)
        project_object_id = cast(ObjectId, project.id)

        project_files = await self.get_project_files(
            db_client=db_client, project_object_id=project_object_id, file_id=options.file_id
        )
        if project_files is None:
            return ProcessResult(is_success=False, signal=ResponseSignal.FILE_ID_ERROR.value)
        if not project_files:
            return ProcessResult(is_success=False, signal=ResponseSignal.NO_FILES_ERROR.value)

        files_chunks = self.chunk_project_files(
            project_files=project_files, project_object_id=project_object_id, options=options
        )
        if files_chunks.failure_signal:
            return ProcessResult(is_success=False, signal=files_chunks.failure_signal, report=files_chunks.report)

        chunk_repository = await ChunkModel.create_instance(db_client=db_client)
        # Reset only once every file chunked fine, so a failed run keeps the old chunks (B4).
        if options.do_reset == RESET_CHUNKS_FLAG:
            await chunk_repository.delete_chunks_by_project_id(project_id=project_object_id)

        inserted_chunks = await chunk_repository.insert_many_chunks(chunks=files_chunks.records)
        return ProcessResult(
            is_success=True, signal=ResponseSignal.PROCESSING_SUCCESS.value,
            inserted_chunks=inserted_chunks, processed_files=files_chunks.processed_files,
            report=files_chunks.report,
        )

    async def get_project_files(self, db_client: AsyncIOMotorDatabase, project_object_id: ObjectId,
                                file_id: str | None) -> dict[ObjectId, str] | None:
        """
        Purpose: Map asset id -> stored file name for the file(s) to process.
        Args:
            db_client: Mongo database handle.
            project_object_id: Mongo id of the project.
            file_id: one stored file name, or None for every file asset of the project.
        Returns:
            {asset_id: file_id}; None when file_id is given but the project has no such asset;
            an empty dict when the project has no files.
        """
        asset_repository = await AssetModel.create_instance(db_client=db_client)
        if file_id:
            asset = await asset_repository.get_asset_record(asset_project_id=project_object_id, asset_name=file_id)
            if asset is None:
                return None
            return {cast(ObjectId, asset.id): asset.asset_name}

        assets = await asset_repository.get_all_project_assets(
            asset_project_id=project_object_id, asset_type=AssetTypeEnum.FILE.value
        )
        return {cast(ObjectId, asset.id): asset.asset_name for asset in assets}

    def chunk_project_files(self, project_files: dict[ObjectId, str], project_object_id: ObjectId,
                            options: ProcessOptions) -> FilesChunks:
        """
        Purpose: Chunk every file; a file that cannot be loaded is logged and skipped (like the course).
        Args:
            project_files: {asset_id: file_id} from get_project_files.
            project_object_id: Mongo id of the project.
            options: chunking method, chunk sizes and law info.
        Returns:
            FilesChunks with every file's records; failure_signal is processing_failed when a loaded file
            gives no chunks, or law_articles_not_found when an article-method file has no heading.
        """
        result = FilesChunks(records=[])
        for asset_id, file_id in project_files.items():
            file_content = self.get_file_content(file_id=file_id)
            if file_content is None:
                logger.error(f"Error while processing file: {file_id}")
                continue

            file_chunks, result.report = self.split_file(file_content=file_content, file_id=file_id, options=options)
            if not file_chunks:
                result.failure_signal = self.empty_chunks_signal(options=options)
                return result

            result.records.extend(self.build_chunk_records(
                file_chunks=file_chunks, project_object_id=project_object_id, asset_object_id=asset_id
            ))
            result.processed_files += 1
        return result

    def split_file(self, file_content: list[Document], file_id: str,
                   options: ProcessOptions) -> tuple[list[Document], dict[str, Any] | None]:
        """
        Purpose: Split one loaded file with the chosen method.
        Args:
            file_content: documents returned by get_file_content.
            file_id: stored file name.
            options: chunking method, chunk sizes and law info.
        Returns:
            (chunks, report); report is None for the character method.
        """
        if options.chunking_method == ChunkingMethodEnum.ARTICLE and options.law is not None:
            result = self.process_law_file_contents(file_content=file_content, law=options.law)
            return result.chunks, result.report
        chunks = self.process_file_contents(
            file_content=file_content, file_id=file_id,
            chunk_size=options.chunk_size, overlap_size=options.overlap_size,
        )
        return chunks, None

    def process_law_file_contents(self, file_content: list[Document], law: LawInfo) -> LawChunkingResult:
        """
        Purpose: Split a law file by article, keeping every chunk under the embedding limit.
        Args:
            file_content: documents returned by get_file_content (PDF pages are joined first).
            law: law name, number and year from the request.
        Returns:
            LawChunkingResult (chunks + report).
        """
        text = "\n".join(document.page_content for document in file_content)
        return LawArticleChunker(max_characters=self.article_max_characters()).split(text=text, law=law)

    def article_max_characters(self) -> int:
        """
        Purpose: Longest article chunk: the embedding limit, or less if the provider cuts input earlier.
        Returns:
            min(EMBEDDING_MAX_CHARACTERS, DEFAULT_INPUT_MAX_CHARACTERS when it is set).
        """
        provider_limit = self.app_settings.DEFAULT_INPUT_MAX_CHARACTERS
        return min(EMBEDDING_MAX_CHARACTERS, provider_limit) if provider_limit else EMBEDDING_MAX_CHARACTERS

    def empty_chunks_signal(self, options: ProcessOptions) -> str:
        """
        Purpose: Pick the error for a file that gave no chunks; article mode never falls back to characters.
        Args:
            options: the process options.
        Returns:
            law_articles_not_found for the article method, otherwise processing_failed.
        """
        if options.chunking_method == ChunkingMethodEnum.ARTICLE:
            return ResponseSignal.LAW_ARTICLES_NOT_FOUND.value
        return ResponseSignal.PROCESSING_FAILED.value

    def build_chunk_records(self, file_chunks: list[Document], project_object_id: ObjectId,
                            asset_object_id: ObjectId | None = None) -> list[DataChunk]:
        """
        Purpose: Turn splitter output into DataChunk records numbered from 1 (per file, like the course).
        Args:
            file_chunks: chunks returned by process_file_contents.
            project_object_id: Mongo id of the owning project.
            asset_object_id: Mongo id of the file asset the chunks come from.
        Returns:
            DataChunk list in the same order as file_chunks.
        """
        return [
            DataChunk(
                chunk_text=chunk.page_content,
                chunk_metadata=chunk.metadata,
                chunk_order=order,
                chunk_project_id=project_object_id,
                chunk_asset_id=asset_object_id,
            )
            for order, chunk in enumerate(file_chunks, start=1)
        ]
