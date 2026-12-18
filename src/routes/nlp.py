from fastapi import APIRouter, Depends, HTTPException, UploadFile, status, Request
from fastapi.responses import JSONResponse
from src.helpers.config import get_settings, Settings
from src.helpers.Constants import NLP_ROUTE_PREFIX, LOGGER_NAME
from src.controllers import DataController, ProcessController
from src.controllers.ProcessController import ProcessOptions
from .schemes.data import ProcessRequest
import logging 
from src.routes.schemes.nlp import PushRequest
from ..models.ProjectModel import ProjectModel
from src.controllers.NLPController import NLPController
from ..models import ResponseSignal
from ..models.ChunkModel import ChunkModel

logger = logging.getLogger(LOGGER_NAME)

nlp_router = APIRouter(
    prefix=NLP_ROUTE_PREFIX,
    tags=["api_v1", "nlp"],
)


@nlp_router.post("/index/push/{project_id}")
async def index_project(request: Request, project_id: str, do_reset: PushRequest):
    
    project_model = await ProjectModel.create_instance(
        db_client= request.app.db_client
    )
    
    chunk_model = await ChunkModel.create_instance(
        db_client=request.app.db_client
    )
    
    project = await project_model.get_project_or_create_one(
        project_id=project_id
    )

    if not project:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "signal": ResponseSignal.PROJECT_NOT_FOUND_ERROR.value
            }
        )
    nlp_controller = NLPController(
        vectordb_client=request.app.vectordb_client,
        embedding_client=request.app.embedding_client,
        generation_client=request.app.generation_client
    )
    
    has_recorde = True
    page_no = 1
    inserted_items_counts = 0
    
    while has_recorde:
        page_chunks = chunk_model.get_project_chunks(project_id=project._id, 
                                                     page_no=page_no)
        if len(page_chunks):
            page_no += 1
            
        if not page_chunks or len(page_chunks) == 0:
            has_recorde = False
            break
        
        is_inserted = nlp_controller.index_into_vector_db(
            project=project,
            chunks=page_chunks,
            do_reset=PushRequest.do_reset
        )
        
        if not is_inserted:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    "signal" : ResponseSignal.INSERT_INTO_VECTORDB_ERROR.value
                }
            )
        inserted_items_counts += len(page_chunks)
        
    return JSONResponse(
        content={
            "signal" : ResponseSignal.INSERT_INTO_VECTORDB_SUCCESS.value,
            "inserted_items_counts" : inserted_items_counts
            
        }
    )
            
            