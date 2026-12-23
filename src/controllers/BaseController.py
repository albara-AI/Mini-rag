"""Base controller: shared settings plus the files and database directories used by every controller."""
from src.helpers.config import Settings, get_settings
from src.helpers.Constants import DATABASE_DIR_RELATIVE_PATH, FILE_ID_RANDOM_LENGTH, FILES_DIR_RELATIVE_PATH
import os
import secrets
import string
class BaseController():
    """
    Purpose: Parent of all controllers; loads settings and resolves the uploads and database folders.
    """
    def __init__(self, settings: Settings | None = None) -> None:
        """
        Purpose: Keep the settings and set base_dir (src/), file_dir (src/assets/file)
                 and database_dir (src/assets/database).
        Args:
            settings: injected settings; defaults to the cached get_settings().
        """
        self.app_settings = settings or get_settings()
        
        self.base_dir = os.path.dirname(os.path.dirname(__file__))
        self.file_dir = os.path.join(
            self.base_dir,
            FILES_DIR_RELATIVE_PATH
        )
        self.database_dir = os.path.join(
            self.base_dir,
            DATABASE_DIR_RELATIVE_PATH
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

    def get_database_path(self, db_name: str) -> str:
        """
        Purpose: Return the folder of a local database, creating it if needed.
        Args:
            db_name: folder name of the database (e.g. VECTOR_DB_PATH).
        Returns:
            Absolute path database_dir/<db_name>.
        Raises:
            ValueError: if the resolved folder is not a direct child of database_dir.
        """
        database_path = os.path.join(self.database_dir, db_name)
        # db_name comes from .env; never let it point outside database_dir (e.g. "../file").
        if os.path.dirname(os.path.realpath(database_path)) != os.path.realpath(self.database_dir):
            raise ValueError("db_name resolves outside the database directory")
        os.makedirs(database_path, exist_ok=True)

        return database_path
