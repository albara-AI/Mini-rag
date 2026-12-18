import logging

from fastapi import APIRouter, Depends, Request, status
from fastapi.responses import JSONResponse

from src.controllers.NLPController import NLPController
from src.helpers.Constants import LOGGER_NAME, NLP_ROUTE_PREFIX
from src.models import ResponseSignal
from src.routes.data import validate_project_id
from src.routes.schemes.nlp import PushRequest, SearchRequest

logger = logging.getLogger(LOGGER_NAME)

nlp_router = APIRouter(
    prefix=NLP_ROUTE_PREFIX,
    tags=["api_v1", "nlp"],
)


@nlp_router.post("/index/push/{project_id}")
async def index_project(request: Request, push_request: PushRequest,
                        project_id: str = Depends(validate_project_id)) -> JSONResponse:

    project = await NLPController.get_project(db_client=request.app.db_client, project_id=project_id)

    if not project:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"signal": ResponseSignal.PROJECT_NOT_FOUND_ERROR.value},
        )

    # Like the course: built without template_parser, so this raises TypeError (500). Kept on purpose (TD-012).
    nlp_controller = NLPController(  # pyright: ignore[reportCallIssue]
        vectordb_client=request.app.vectordb_client,
        generation_client=request.app.generation_client,
        embedding_client=request.app.embedding_client,
    )

    has_records = True
    page_no = 1
    inserted_items_count = 0
    idx = 0

    while has_records:
        page_chunks = await nlp_controller.get_project_chunks_page(
            db_client=request.app.db_client, project=project, page_no=page_no
        )
        if len(page_chunks):
            page_no += 1

        if not page_chunks or len(page_chunks) == 0:
            has_records = False
            break

        # Like the course: ids are a counter that starts at 0 on every request and goes on across pages.
        chunks_ids = list(range(idx, idx + len(page_chunks)))
        idx += len(page_chunks)

        # Like the course: do_reset is sent with every page, so each page can wipe the previous ones.
        is_inserted = nlp_controller.index_into_vector_db(
            project=project,
            chunks=page_chunks,
            chunks_ids=chunks_ids,
            do_reset=bool(push_request.do_reset),
        )

        if not is_inserted:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"signal": ResponseSignal.INSERT_INTO_VECTORDB_ERROR.value},
            )

        inserted_items_count += len(page_chunks)

    return JSONResponse(
        content={
            "signal": ResponseSignal.INSERT_INTO_VECTORDB_SUCCESS.value,
            "inserted_items_count": inserted_items_count,
        }
    )


@nlp_router.get("/index/info/{project_id}")
async def get_project_index_info(request: Request,
                                 project_id: str = Depends(validate_project_id)) -> JSONResponse:

    project = await NLPController.get_project(db_client=request.app.db_client, project_id=project_id)

    # Like the course: built without template_parser, so this raises TypeError (500). Kept on purpose (TD-012).
    nlp_controller = NLPController(  # pyright: ignore[reportCallIssue]
        vectordb_client=request.app.vectordb_client,
        generation_client=request.app.generation_client,
        embedding_client=request.app.embedding_client,
    )

    collection_info = nlp_controller.get_vector_db_collection_info(project=project)

    return JSONResponse(
        content={
            "signal": ResponseSignal.VECTORDB_COLLECTION_RETRIEVED.value,
            "collection_info": collection_info,
        }
    )


@nlp_router.post("/index/search/{project_id}")
async def search_index(request: Request, search_request: SearchRequest,
                       project_id: str = Depends(validate_project_id)) -> JSONResponse:

    project = await NLPController.get_project(db_client=request.app.db_client, project_id=project_id)

    nlp_controller = NLPController(
        vectordb_client=request.app.vectordb_client,
        generation_client=request.app.generation_client,
        embedding_client=request.app.embedding_client,
        template_parser=request.app.template_parser,
    )

    results = nlp_controller.search_vector_db_collection(
        project=project, text=search_request.text, limit=search_request.limit or 5
    )

    if not results or isinstance(results, bool):
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"signal": ResponseSignal.VECTORDB_SEARCH_ERROR.value},
        )

    return JSONResponse(
        content={
            "signal": ResponseSignal.VECTORDB_SEARCH_SUCCESS.value,
            "results": [result.model_dump() for result in results],
        }
    )


@nlp_router.post("/index/answer/{project_id}")
async def answer_rag(request: Request, search_request: SearchRequest,
                     project_id: str = Depends(validate_project_id)) -> JSONResponse:

    project = await NLPController.get_project(db_client=request.app.db_client, project_id=project_id)

    nlp_controller = NLPController(
        vectordb_client=request.app.vectordb_client,
        generation_client=request.app.generation_client,
        embedding_client=request.app.embedding_client,
        template_parser=request.app.template_parser,
    )

    answer, full_prompt, chat_history = nlp_controller.answer_rag_question(
        project=project, query=search_request.text, limit=search_request.limit or 5
    )

    if not answer:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"signal": ResponseSignal.RAG_ANSWER_ERROR.value},
        )

    return JSONResponse(
        content={
            "signal": ResponseSignal.RAG_ANSWER_SUCCESS.value,
            "answer": answer,
            "full_prompt": full_prompt,
            "chat_history": chat_history,
        }
    )
