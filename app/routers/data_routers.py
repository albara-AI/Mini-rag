"""Data API router: upload files to a project and process them into stored chunks."""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, status, Request
from fastapi.responses import JSONResponse
from app.helpers.config import get_settings, Settings
from app.helpers.constants import DATA_ROUTE_PREFIX
from app.controllers import data_controllers, process_controllers
from app.controllers.process_controllers import ProcessOptions
from .schemes.data_schemes import process_request


# TECH-DEBT: see docs/tech-debt-tracker.md#td-002 (no authentication or project ownership checks)
data_router = APIRouter(
    prefix=DATA_ROUTE_PREFIX,
    tags=["api_v1", "data"],
)



def validate_project_id(project_id: str) -> str:
    """
    Purpose: Reject project ids that are not alphanumeric before they reach the filesystem or DB.
    Args:
        project_id: path parameter from the URL.
    Returns:
        The same project_id when valid.
    Raises:
        HTTPException: 422 when project_id is not alphanumeric (same rule as the Project schema).
    """
    if not project_id.isalnum():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="project_id must be alphanumeric",
        )
    return project_id


@data_router.post("/upload/{project_id}")
async def upload_file(request : Request, file : UploadFile, project_id : str = Depends(validate_project_id),
                       app_settings : Settings = Depends(get_settings)) -> JSONResponse:
    """
    Purpose: POST /api/v1/data/upload/{project_id} - validate an uploaded file, save it in the project
             folder and record it as an asset.
    Args:
        request: current request (gives access to app.db_client).
        file: multipart file sent by the client.
        project_id: alphanumeric project id from the URL (validated by validate_project_id).
        app_settings: injected settings passed to the controller.
    Returns:
        200 {"signal", "file_id", "asset_id", "project_id"} on success;
        400 {"signal"} when validation or the disk write fails.
    """
    result = await data_controllers(settings=app_settings).upload_project_file(
        db_client=request.app.db_client, project_id=project_id, file=file
    )
    if not result.is_success:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"signal": result.signal})

    return JSONResponse(
        content={
            "signal": result.signal,
            "file_id": result.file_id,
            "asset_id": result.asset_id,
            "project_id": result.project_id,
        }
    )


@data_router.post("/process/{project_id}")
async def process_endpoint(request: Request, process_request: process_request, project_id: str = Depends(validate_project_id)) -> JSONResponse:
    """
    Purpose: POST /api/v1/data/process/{project_id} - split one stored file into chunks and save them,
             optionally replacing the project's existing chunks.
    Args:
        request: current request (gives access to app.db_client).
        process_request: body with file_id, chunck_size, overlap_size and do_reset.
        project_id: alphanumeric project id from the URL (validated by validate_project_id).
    Returns:
        200 {"signal", "inserted_chunks"} on success;
        400 {"signal": "processing failed"} for unsafe/unsupported files or empty results.
    """
    options = ProcessOptions(
        file_id=process_request.file_id,
        chunk_size=process_request.chunck_size,
        overlap_size=process_request.overlap_size,
        do_reset=process_request.do_reset,
    )
    result = await process_controllers(project_id=project_id).process_project_file(
        db_client=request.app.db_client, options=options
    )
    if not result.is_success:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"signal": result.signal})

    return JSONResponse(content={"signal": result.signal, "inserted_chunks": result.inserted_chunks})
