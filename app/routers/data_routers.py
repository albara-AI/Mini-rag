from fastapi import FastAPI, APIRouter, Depends, UploadFile, status
from fastapi.responses import JSONResponse
from app.helpers.config import get_settings, Settings
from app.controllers import data_controllers, project_controllers
import os
import aiofiles
from app.models import responses_signal
import logging
from .schemes.data_schemes import process_request
from app.controllers import process_controllers


data_router = APIRouter(
    prefix="/api/v1/data",
    tags=["api_v1", "data"],
)

@data_router.post("/upload/{project_id}")
async def upload_file(project_id : str , file : UploadFile,
                       app_settings : Settings = Depends(get_settings)):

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

        logger.error(f"Error while uploading file: {e}") # type: ignore

        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "signal": responses_signal.FILE_UPLOAD_FAILED.value
            }
        )

    return JSONResponse(
            content={
                "signal": responses_signal.FILE_UPLOAD_SUCCESS.value,
                "file_id": file_id
            }
        ) 
    

@data_router.post("/process/{project_id}")
async def process_endpoint(project_id : str, process_request : process_request):
    file_id = process_request.file_id
    chunck_size = process_request.chunck_size
    overlap_size = process_request.overlap_size
    do_reset = process_request.do_reset
    
    ProcessRontrollers = process_controllers(project_id = project_id)
    
    file_content = ProcessRontrollers.get_file_content(file_id = file_id)    
    
    if file_content is None:
        return JSONResponse(
            status_code = status.HTTP_400_BAD_REQUEST,
            content = {
                "signal": responses_signal.PROCESSING_FAILED.value}
        )
        
    file_chunks = ProcessRontrollers.process_file_contents(
        file_content = file_content,
        file_id = file_id,
        chunk_size = chunck_size,
        overlap_size = overlap_size,
        
    )
    
    if file_chunks is None or len(file_chunks) == 0:
        return JSONResponse(
            status_code = status.HTTP_400_BAD_REQUEST,
            content = {
                "signal" : responses_signal.PROCESSING_FAILED.value
    
            }
        )
    return file_chunks