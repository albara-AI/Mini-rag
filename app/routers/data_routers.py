from fastapi import FastAPI, APIRouter, Depends, HTTPException, UploadFile, status, Request
from fastapi.responses import JSONResponse
from app.helpers.config import get_settings, Settings
from app.controllers import data_controllers, project_controllers
import os
import aiofiles
from app.models import responses_signal
import logging
from .schemes.data_schemes import process_request
from app.controllers import process_controllers
from app.models.project_models import project_model
from app.models.db_schemes.data_chunk import DataChunk
from app.models.enums.AssetTypeEnum import AssetTypeEnum
from app.models.chunk_model import ChunkModel
from app.models.assets_model import assets_model , Asset


"""
# ObjectId: use inside the code and with Mongo (_id, references like chunk_project_id, queries);
        Mongo matches the type, so str won't match.
# str: use at the edges (JSON responses, URLs, logs), because JSON can't serialize ObjectId.
# Convert: str(obj_id) when sending out, ObjectId(text) when receiving (check with ObjectId.is_valid first).
"""


# TECH-DEBT: see docs/tech-debt-tracker.md#td-002 (no authentication or project ownership checks)
data_router = APIRouter(
    prefix="/api/v1/data",
    tags=["api_v1", "data"],
)


logger = logging.getLogger("uvicorn.error")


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
                       app_settings : Settings = Depends(get_settings)):  # all info comming and carries the app from main

    ProjectModel = await project_model.create_instance(
        db_client=request.app.db_client
    )   
    project = await ProjectModel.get_project_or_create_one(
        project_id=project_id
    )
    
    
    
    
    #validate the file properties
    is_valid, result_signal = data_controllers().validate_upload_file(file = file)
    
    if not is_valid:
        return JSONResponse(
            status_code = status.HTTP_400_BAD_REQUEST,
            content={
                "signal" : result_signal
            }
        )
    

    project_dir_path = project_controllers().get_project_path(project_id=project_id)    
    file_path, file_id = data_controllers().generate_unique_filepath(
        orig_file_name=file.filename or "unnamed",
        project_id=project_id
    )

    try:
        async with aiofiles.open(file_path, "wb") as f:
            while chunk := await file.read(app_settings.FILE_DEFAULT_CHUNK_SIZE):
                await f.write(chunk)
    except Exception as e:

        logger.error(f"Error while uploading file: {e}") 

        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "signal": responses_signal.FILE_UPLOAD_FAILED.value
            }
        )

    #store the assets in the database

    # store the assets in the database
    asset_model = await assets_model.create_instance(
        db_client=request.app.db_client
    )

    asset_resource = Asset(
        asset_project_id=project.id,  # type: ignore
        asset_type=AssetTypeEnum.FILE.value,
        asset_name=file_id,
        asset_size=os.path.getsize(file_path),
    )

    asset_record = await asset_model.create_project(asset=asset_resource)

    return JSONResponse(
        content={
            "signal": responses_signal.FILE_UPLOAD_SUCCESS.value,
            "file_id": file_id,
            "asset_id": str(asset_record.id),
            "project_id": str(project.id),
        }
    )
    
@data_router.post("/process/{project_id}")
async def process_endpoint(request: Request, process_request: process_request, project_id: str = Depends(validate_project_id)):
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

    if do_reset == 1:
        _ = await Chunk_Model.delete_chunks_by_project_id(
        project_id=project.id  # type: ignore
     )

    file_chunk_record = [
        DataChunk(
            chunk_text=chunk.page_content,
            chunk_metadata=chunk.metadata,
            chunk_order=i + 1,
            chunk_project_id=project.id,  # type: ignore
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