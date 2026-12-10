"""Base controller: shared settings and the files directory used by every controller."""
from app.helpers.config import Settings, get_settings
from app.helpers.constants import FILE_ID_RANDOM_LENGTH, FILES_DIR_RELATIVE_PATH
import os
import secrets
import string
class base_controllers():
    """
    Purpose: Parent of all controllers; loads settings and resolves the uploads folder.
    """
    def __init__(self, settings: Settings | None = None) -> None:
        """
        Purpose: Keep the settings and set base_dir (app/) and file_dir (app/assets/file).
        Args:
            settings: injected settings; defaults to the cached get_settings().
        """
        self.app_settings = settings or get_settings()
        
        self.base_dir = os.path.dirname(os.path.dirname(__file__))
        self.file_dir = os.path.join(
            self.base_dir,
            FILES_DIR_RELATIVE_PATH
        )
    def generate_random_string(self, length: int=FILE_ID_RANDOM_LENGTH) -> str:
        """
        Purpose: Build an unpredictable lowercase alphanumeric key for file names.
        Args:
            length: number of characters (default FILE_ID_RANDOM_LENGTH = 12).
        Returns:
            Random string of [a-z0-9] with the given length.
        """
        alphabet = string.ascii_lowercase + string.digits
        return ''.join(secrets.choice(alphabet) for _ in range(length))