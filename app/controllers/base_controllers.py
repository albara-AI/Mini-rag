"""Base controller: shared settings and the files directory used by every controller."""
from app.helpers.config import get_settings
import os
import secrets
import string
class base_controllers():
    """
    Purpose: Parent of all controllers; loads settings and resolves the uploads folder.
    """
    def __init__(self):
        """
        Purpose: Load settings and set base_dir (app/) and file_dir (app/assets/file).
        """
        self.app_settings = get_settings()
        
        self.base_dir = os.path.dirname(os.path.dirname(__file__))
        self.file_dir = os.path.join(
            self.base_dir,
            "assets/file"
        )
    def generate_random_string(self, length: int=12):
        """
        Purpose: Build an unpredictable lowercase alphanumeric key for file names.
        Args:
            length: number of characters (default 12).
        Returns:
            Random string of [a-z0-9] with the given length.
        """
        alphabet = string.ascii_lowercase + string.digits
        return ''.join(secrets.choice(alphabet) for _ in range(length))