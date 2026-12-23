"""Enum of asset kinds stored in the assets collection."""
from enum import Enum

class AssetTypeEnum(Enum):
    """
    Purpose: Allowed values of Asset.asset_type.
    """
    FILE = "file"