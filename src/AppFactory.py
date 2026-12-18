"""Application factory: builds the FastAPI app, its middleware, DB lifecycle hooks and routes."""
from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response, status
from fastapi.responses import JSONResponse
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from src.helpers.config import get_settings
from src.helpers.Constants import BYTES_PER_MB, MULTIPART_OVERHEAD_BYTES, UPLOAD_PATH_PREFIX
from src.models import ResponseSignal
from src.routes import base, data, nlp
from src.stores.llm.LLMInterface import LLMInterface
from src.stores.llm.LLMProviderFactory import LLMProviderFactory
from src.stores.vectordb.VectorDBProviderFactory import VectorDBProviderFactory
from src.stores.vectordb.VectorDBInterface import VectorDBInterface  # 🔧 import the class, not the module

def is_upload_too_large(request: Request) -> bool:
    """
    Purpose: Decide from the Content-Length header alone whether an upload exceeds FILE_MAX_SIZE.
    Args:
        request: incoming HTTP request (body not read yet).
    Returns:
        True only for upload requests whose declared length is over the limit plus multipart overhead.
    """
    if request.method != "POST" or not request.url.path.startswith(UPLOAD_PATH_PREFIX):
        return False
    content_length = request.headers.get("content-length", "")
    if not content_length.isdigit():
        return False
    max_bytes = get_settings().FILE_MAX_SIZE * BYTES_PER_MB + MULTIPART_OVERHEAD_BYTES
    return int(content_length) > max_bytes


async def reject_oversized_upload(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
    """
    Purpose: HTTP middleware that answers 400 file_size_exceeded before an oversized upload body is received.
    Args:
        request: incoming HTTP request.
        call_next: next handler in the middleware chain.
    Returns:
        A 400 JSONResponse for oversized uploads, otherwise the downstream response.
    """
    if is_upload_too_large(request):
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"signal": ResponseSignal.FILE_SIZE_EXCEEDED.value},
        )
    return await call_next(request)


# 🔧 docstring now mentions the LLM and vector DB clients
class MiniRagApp(FastAPI):
    """
    Purpose: FastAPI app that declares the clients set at startup: Mongo, LLM (generation, embedding) and vector DB.
    """

    mongo_conn: AsyncIOMotorClient
    db_client: AsyncIOMotorDatabase
    generation_client: LLMInterface
    embedding_client: LLMInterface
    vectordb_client: VectorDBInterface


# 🔧 docstring: startup/shutdown hooks now cover Mongo, LLM and vector DB
def create_app() -> MiniRagApp:
    """
    Purpose: Build a new FastAPI app with the upload-size middleware, startup/shutdown hooks
             (Mongo, LLM and vector DB clients) and all routes.
    Returns:
        The configured FastAPI application.
    """
    app = MiniRagApp()
    app.middleware("http")(reject_oversized_upload)

    # 🔧 docstring now covers the vector DB client and its errors
    @app.on_event("startup")
    async def startup_db_client() -> None:
        """
        Purpose: Open the Mongo client, create the LLM clients and connect the vector DB on startup.
        Exposes app.db_client, app.generation_client, app.embedding_client and app.vectordb_client.
        Raises:
            ValueError: if GENERATION_BACKEND, EMBEDDING_BACKEND or VECTOR_DB_BACKEND is not a known provider,
                        a model setting (GENERATION_MODEL_ID, EMBEDDING_MODEL_ID, EMBEDDING_MODEL_SIZE) is unset,
                        or a vector DB setting (VECTOR_DB_PATH, VECTOR_DB_DISTANCE_METHOD) is missing or invalid.
        """
        settings = get_settings()
        app.mongo_conn = AsyncIOMotorClient(
            settings.MONGODB_URL,
            serverSelectionTimeoutMS=settings.MONGODB_TIMEOUT_MS,
        )
        app.db_client = app.mongo_conn[settings.MONGODB_DATABASE]

        llm_provider_factory = LLMProviderFactory(settings)
        vector_DB_provider_factory = VectorDBProviderFactory(settings)
        # 🔧 removed trailing whitespace from the blank line below

        generation_client = llm_provider_factory.create(provider=settings.GENERATION_BACKEND)
        if generation_client is None:
            raise ValueError(f"Unknown GENERATION_BACKEND: {settings.GENERATION_BACKEND}")
        if settings.GENERATION_MODEL_ID is None:
            raise ValueError("GENERATION_MODEL_ID must be set")
        generation_client.set_generation_model(model_id=settings.GENERATION_MODEL_ID)
        app.generation_client = generation_client

        embedding_client = llm_provider_factory.create(provider=settings.EMBEDDING_BACKEND)
        if embedding_client is None:
            raise ValueError(f"Unknown EMBEDDING_BACKEND: {settings.EMBEDDING_BACKEND}")
        if settings.EMBEDDING_MODEL_ID is None or settings.EMBEDDING_MODEL_SIZE is None:
            raise ValueError("EMBEDDING_MODEL_ID and EMBEDDING_MODEL_SIZE must be set")
        embedding_client.set_embedding_model(
            model_id=settings.EMBEDDING_MODEL_ID,
            embedding_size=settings.EMBEDDING_MODEL_SIZE,
        )
        app.embedding_client = embedding_client

        vectordb_client = vector_DB_provider_factory.create(provider=settings.VECTOR_DB_BACKEND)
        if vectordb_client is None:
            raise ValueError(f"Unknown VECTOR_DB_BACKEND: {settings.VECTOR_DB_BACKEND}")
        vectordb_client.connect()
        app.vectordb_client = vectordb_client

    # 🔧 added blank line before the shutdown hook
    # 🔧 docstring now mentions closing the vector DB
    @app.on_event("shutdown")
    async def shutdown_db_client() -> None:
        """
        Purpose: Close the Mongo client and disconnect the vector DB when the app shuts down.
        """
        app.mongo_conn.close()
        app.vectordb_client.disconnect()

    app.include_router(base.base_router)
    app.include_router(data.data_router)
    app.include_router(nlp.nlp_router)
    return app