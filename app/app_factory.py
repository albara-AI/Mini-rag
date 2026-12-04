"""Application factory: builds the FastAPI app, its middleware, DB lifecycle hooks and routers."""
from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response, status
from fastapi.responses import JSONResponse
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.helpers.config import get_settings
from app.helpers.constants import BYTES_PER_MB, MULTIPART_OVERHEAD_BYTES, UPLOAD_PATH_PREFIX
from app.models import responses_signal
from app.routers import base_routers, data_routers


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
            content={"signal": responses_signal.FILE_SIZE_EXCEEDED.value},
        )
    return await call_next(request)


class MiniRagApp(FastAPI):
    """
    Purpose: FastAPI app that declares the Mongo client and database attributes set at startup.
    """

    mongo_conn: AsyncIOMotorClient
    db_client: AsyncIOMotorDatabase


def create_app() -> MiniRagApp:
    """
    Purpose: Build a new FastAPI app with the upload-size middleware, Mongo startup/shutdown hooks and all routers.
    Returns:
        The configured FastAPI application.
    """
    app = MiniRagApp()
    app.middleware("http")(reject_oversized_upload)

    @app.on_event("startup")
    async def startup_db_client() -> None:
        """
        Purpose: Open the Mongo client on startup and expose the database as app.db_client.
        """
        settings = get_settings()
        app.mongo_conn = AsyncIOMotorClient(
            settings.MONGODB_URL,
            serverSelectionTimeoutMS=settings.MONGODB_TIMEOUT_MS,
        )
        app.db_client = app.mongo_conn[settings.MONGODB_DATABASE]

    @app.on_event("shutdown")
    async def shutdown_db_client() -> None:
        """
        Purpose: Close the Mongo client when the app shuts down.
        """
        app.mongo_conn.close()

    app.include_router(base_routers.base_router)
    app.include_router(data_routers.data_router)
    return app