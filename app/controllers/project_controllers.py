from .base_controllers import base_controllers
from fastapi import UploadFile
from app.models import responses_signal
import os 

class project_controllers(base_controllers):
    def __init__(self):
        super().__init__()
        
    def get_project_path(self, project_id : str):
        project_dir = os.path.join(
            self.file_dir, 
            project_id
        )
        if not os.path.exists(project_id):
            os.makedirs(project_dir, exist_ok=True)
            
        return project_dir