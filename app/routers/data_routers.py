"""Data API router: upload files to a project and process them into stored chunks."""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, status, Request
from fastapi.responses import JSONResponse
from app.helpers.config import get_settings, Settings
from app.helpers.constants import DATA_ROUTE_PREFIX, RESET_CHUNKS_FLAG
from app.controllers import data_controllers
from app.models import responses_signal
from typing import cast

from bson.objectid import ObjectId
from .schemes.data_schemes import process_request
from app.controllers import process_controllers
from app.models.project_models import project_model
from app.models.db_schemes.data_chunk import DataChunk
from app.models.chunk_model import ChunkModel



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
    file_id = process_request.file_id
    chunck_size = process_request.chunck_size
    overlap_size = process_request.overlap_size
    do_reset = process_request.do_reset

    ProjectModel = await project_model.create_instance(
        db_client=request.app.db_client
    )
    
     
        
    project = await ProjectModel.get_project_or_create_one(
        project_id=project_id
    )

    ProcessRontrollers = process_controllers(project_id=project_id)
    file_content = ProcessRontrollers.get_file_content(file_id=file_id)
    if file_content is None:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"signal": responses_signal.PROCESSING_FAILED.value}
        )

    file_chunks = ProcessRontrollers.process_file_contents(
        file_content=file_content,
        file_id=file_id,
        chunk_size=chunck_size,
        overlap_size=overlap_size,
    )
    
    
    Chunk_Model = await ChunkModel.create_instance(
        db_client=request.app.db_client
    )
    
    if file_chunks is None or len(file_chunks) == 0:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"signal": responses_signal.PROCESSING_FAILED.value}
        )

    # do_reset is an int flag in the API (0/1), so only the exact value 1 clears old chunks.
    if do_reset == RESET_CHUNKS_FLAG:
        await Chunk_Model.delete_chunks_by_project_id(
            project_id=cast(ObjectId, project.id)
        )

    file_chunk_record = [
        DataChunk(
            chunk_text=chunk.page_content,
            chunk_metadata=chunk.metadata,
            chunk_order=i + 1,
            chunk_project_id=cast(ObjectId, project.id),
        )
        for i, chunk in enumerate(file_chunks)
    ]
    

    
    no_records = await Chunk_Model.insert_many_chunks(chunks=file_chunk_record)

    return JSONResponse(
        content={
            "signal": responses_signal.PROCESSING_SUCCESS.value,
            "inserted_chunks": no_records,
        }
    )   