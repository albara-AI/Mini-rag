from .base_controllers import base_controllers
from .project_controllers import project_controllers
import os 
from langchain_community.document_loaders import TextLoader
from langchain_community.document_loaders import PyMuPDFLoader    
from app.models import procces_enums
from langchain_text_splitters import RecursiveCharacterTextSplitter

    
class process_controllers(base_controllers):
    
    def __init__(self, project_id : str):
        super().__init__()
        self.project_id = project_id
        self.project_path = project_controllers().get_project_path(project_id= project_id)
        
        
    def get_file_extention(self, file_id : str):
        return os.path.splitext(file_id)[-1]
    
    def get_file_lodder(self, file_id :str):
        
        file_ex = self.get_file_extention(file_id = file_id)
        file_path = os.path.join(
            self.project_path,
            file_id
        )
        
        if file_ex == procces_enums.TXT.value:
            return TextLoader(file_path, encoding="utf-8") # importance for arabic and english mexed
        if file_ex == procces_enums.PDF.value:
            return PyMuPDFLoader(file_path, encoding="utf-8")
        
        return None
    
    def get_file_content(self, file_id : str):
        loader = self.get_file_lodder(file_id)
        
        if loader is None:
            return None
        return loader.load()
    
    def process_file_contents(self, file_content : list, file_id : str,
                              chunk_size : int=100, overlap_size : int=20):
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