"""Base repository shared by all Mongo models."""
from motor.motor_asyncio import AsyncIOMotorDatabase


class base_data_model:
    """
    Purpose: Parent of all repositories; holds the database handle.
    """
    def __init__(self, db_client: AsyncIOMotorDatabase) -> None:
        """
        Purpose: Keep the database handle for subclasses.
        Args:
            db_client: Mongo database handle (Motor or mongomock in tests).
        """
        self.db_client = db_client
