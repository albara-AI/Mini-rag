"""Router-level helpers shared by the API tests."""
import asyncio
from collections.abc import Callable
from typing import Any

import fitz
import pytest
from fastapi.testclient import TestClient

UPLOAD_URL = "/api/v1/data/upload/{project_id}"
PROCESS_URL = "/api/v1/data/process/{project_id}"


def run_async(coroutine: Any) -> Any:
    """
    Purpose: Run a mongomock-motor coroutine from a sync test.
    Args:
        coroutine: awaitable to run.
    Returns:
        The awaited result.
    """
    return asyncio.run(coroutine)


def build_pdf_bytes(text: str) -> bytes:
    """
    Purpose: Build an in-memory one-page PDF.
    Args:
        text: text drawn on the page.
    Returns:
        PDF file bytes.
    """
    document = fitz.open()
    document.new_page().insert_text((72, 72), text)
    return document.tobytes()


@pytest.fixture
def upload_file(client: TestClient) -> Callable[..., Any]:
    """
    Purpose: Return a helper that uploads a file to a project through the API.
    Args:
        client: app test client.
    Returns:
        Function (project_id, filename, content, content_type) -> response.
    """

    def upload(project_id: str, filename: str, content: bytes, content_type: str = "text/plain"):
        """
        Purpose: POST a multipart upload.
        Args:
            project_id: target project id.
            filename: client file name.
            content: file bytes.
            content_type: client content-type.
        Returns:
            The HTTP response.
        """
        return client.post(
            UPLOAD_URL.format(project_id=project_id),
            files={"file": (filename, content, content_type)},
        )

    return upload


@pytest.fixture
def process_file(client: TestClient) -> Callable[..., Any]:
    """
    Purpose: Return a helper that calls the process endpoint.
    Args:
        client: app test client.
    Returns:
        Function (project_id, file_id, **body) -> response.
    """

    def process(project_id: str, file_id: str, **body: Any):
        """
        Purpose: POST a process request.
        Args:
            project_id: target project id.
            file_id: stored file name to process.
            **body: extra request fields (chunck_size, overlap_size, do_reset).
        Returns:
            The HTTP response.
        """
        return client.post(PROCESS_URL.format(project_id=project_id), json={"file_id": file_id, **body})

    return process
