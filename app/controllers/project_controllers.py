"""Project controller: filesystem location of each project's uploads."""
from .base_controllers import base_controllers
import os 

class project_controllers(base_controllers):
    """
    Purpose: Business logic for project folders on disk.
    """
    def get_project_path(self, project_id : str) -> str:
        """
        Purpose: Return the project's uploads folder, creating it if needed.
        Args:
            project_id: validated project id.
        Returns:
            Absolute path file_dir/<project_id>.
        Raises:
            ValueError: if the resolved folder is not a direct child of file_dir.
        """
        project_dir = os.path.join(
            self.file_dir, 
            project_id
        )
        # Defense in depth: the folder must be a direct child of file_dir, whatever the caller validated.
        if os.path.dirname(os.path.realpath(project_dir)) != os.path.realpath(self.file_dir):
            raise ValueError("project_id resolves outside the files directory")
        os.makedirs(project_dir, exist_ok=True)

        return project_dir