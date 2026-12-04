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
        # Defense in depth: the folder must be a direct child of file_dir, whatever the caller validated.
        if os.path.dirname(os.path.realpath(project_dir)) != os.path.realpath(self.file_dir):
            raise ValueError("project_id resolves outside the files directory")
        os.makedirs(project_dir, exist_ok=True)

        return project_dir