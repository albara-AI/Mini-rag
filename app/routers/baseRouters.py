"""Base API router: health/welcome endpoint under /api/v1."""
from fastapi import APIRouter, Depends
from app.helpers.config import get_settings, Settings
from app.helpers.constants import API_V1_PREFIX

base_router = APIRouter(
    prefix=API_V1_PREFIX,
    tags=["api_v1"],
)

@base_router.get("/")
async def welcome(app_settings : Settings = Depends(get_settings)) -> dict[str, str]:
    """
    Purpose: GET /api/v1/ - report the running app name and version.
    Args:
        app_settings: injected application settings.
    Returns:
        {"app_name": ..., "app_version": ...}.
    """
    
    app_name = app_settings.APP_NAME
    app_version = app_settings.APP_VERSION
        
    return {
        "app_name": app_name,
        "app_version": app_version,
    }