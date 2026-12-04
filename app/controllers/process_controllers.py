"""Process controller: load a project's stored file and split it into text chunks."""
from .base_controllers import base_controllers
from .project_controllers import project_controllers
from app.helpers.config import Settings
import os 
from langchain_community.document_loaders import TextLoader
from langchain_community.document_loaders import PyMuPDFLoader    
from app.models import procces_enums
from app.helpers.constants import DEFAULT_CHUNK_SIZE, DEFAULT_OVERLAP_SIZE, TEXT_FILE_ENCODING
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

    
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