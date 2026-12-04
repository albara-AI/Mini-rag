"""Characterization tests for process_controllers (current behavior, bugs included)."""
from pathlib import Path

import fitz
import pytest
from langchain_community.document_loaders import PyMuPDFLoader, TextLoader
from langchain_core.documents import Document

from app.controllers.process_controllers import process_controllers


def write_pdf(path: Path, text: str) -> None:
    """
    Purpose: Create a one-page PDF containing the given text.
    Args:
        path: destination file path.
        text: text drawn on the page.
    """
    document = fitz.open()
    page = document.new_page()
    page.insert_text((72, 72), text)
    document.save(str(path))


@pytest.fixture
def project_dir(files_dir: Path) -> Path:
    """
    Purpose: Path of project "1" inside the temp files dir (created by the controller).
    Args:
        files_dir: temp dir fixture.
    Returns:
        The project folder path.
    """
    return files_dir / "1"


def test_init_creates_project_folder(project_dir: Path) -> None:
    """
    Purpose: Building the controller creates the project folder.
    Args:
        project_dir: expected project folder.
    """
    controller = process_controllers(project_id="1")

    assert controller.project_path == str(project_dir)
    assert project_dir.is_dir()


def test_get_file_extention_returns_last_extension() -> None:
    """
    Purpose: The extension includes the dot and only the last suffix.
    """
    controller = process_controllers(project_id="1")

    assert controller.get_file_extention(file_id="a.tar.txt") == ".txt"
    assert controller.get_file_extention(file_id="noext") == ""


def test_get_file_lodder_returns_text_loader_for_txt() -> None:
    """
    Purpose: .txt files get a TextLoader.
    """
    assert isinstance(process_controllers(project_id="1").get_file_lodder("a.txt"), TextLoader)


def test_get_file_lodder_returns_pdf_loader_for_pdf(project_dir: Path) -> None:
    """
    Purpose: .pdf files get a PyMuPDFLoader.
    Args:
        project_dir: project folder.
    """
    controller = process_controllers(project_id="1")
    write_pdf(project_dir / "a.pdf", "hello")

    assert isinstance(controller.get_file_lodder("a.pdf"), PyMuPDFLoader)


def test_get_file_lodder_missing_pdf_raises_value_error() -> None:
    """
    Purpose: Error case - PyMuPDFLoader checks the path on creation, so a missing PDF raises.
    """
    with pytest.raises(ValueError):
        process_controllers(project_id="1").get_file_lodder("missing.pdf")


def test_get_file_lodder_returns_none_for_unsupported_extension() -> None:
    """
    Purpose: Unsupported extensions return None.
    """
    assert process_controllers(project_id="1").get_file_lodder("a.docx") is None


def test_get_file_content_reads_txt(project_dir: Path) -> None:
    """
    Purpose: A .txt file is loaded into one document with its text.
    Args:
        project_dir: project folder.
    """
    controller = process_controllers(project_id="1")
    (project_dir / "a.txt").write_text("hello مرحبا", encoding="utf-8")

    documents = controller.get_file_content(file_id="a.txt")

    assert len(documents) == 1
    assert documents[0].page_content == "hello مرحبا"


def test_get_file_content_unsupported_returns_none() -> None:
    """
    Purpose: Unsupported extensions give None.
    """
    assert process_controllers(project_id="1").get_file_content(file_id="a.docx") is None


def test_get_file_content_missing_txt_raises() -> None:
    """
    Purpose: Error case - a missing .txt file raises (current behavior, ends as 500 in the API).
    """
    with pytest.raises(Exception):
        process_controllers(project_id="1").get_file_content(file_id="missing.txt")


def test_get_file_content_reads_pdf(project_dir: Path) -> None:
    """
    Purpose: A PDF is loaded into one document per page (fixed in B2).
    Args:
        project_dir: project folder.
    """
    controller = process_controllers(project_id="1")
    write_pdf(project_dir / "a.pdf", "hello pdf")

    documents = controller.get_file_content(file_id="a.pdf")

    assert len(documents) == 1
    assert "hello pdf" in documents[0].page_content


def test_process_file_contents_splits_and_keeps_metadata() -> None:
    """
    Purpose: Text is split by chunk_size and every chunk keeps its source metadata.
    """
    documents = [Document(page_content="a" * 25, metadata={"source": "x.txt"})]

    chunks = process_controllers(project_id="1").process_file_contents(
        file_content=documents, file_id="x.txt", chunk_size=10, overlap_size=0
    )

    assert [len(chunk.page_content) for chunk in chunks] == [10, 10, 5]
    assert all(chunk.metadata == {"source": "x.txt"} for chunk in chunks)


def test_process_file_contents_empty_text_returns_no_chunks() -> None:
    """
    Purpose: Edge case - an empty document produces zero chunks.
    """
    documents = [Document(page_content="", metadata={})]

    assert process_controllers(project_id="1").process_file_contents(file_content=documents, file_id="x.txt") == []


def test_process_file_contents_overlap_bigger_than_chunk_raises() -> None:
    """
    Purpose: Error case - overlap larger than chunk size raises ValueError.
    """
    documents = [Document(page_content="abc", metadata={})]

    with pytest.raises(ValueError):
        process_controllers(project_id="1").process_file_contents(
            file_content=documents, file_id="x.txt", chunk_size=5, overlap_size=10
        )


def test_is_safe_file_id_accepts_plain_name(project_dir: Path) -> None:
    """
    Purpose: A plain file name inside the project folder is safe.
    Args:
        project_dir: project folder.
    """
    assert process_controllers(project_id="1").is_safe_file_id(file_id="abc_a.txt") is True


@pytest.mark.parametrize("file_id", ["", ".", ".."])
def test_is_safe_file_id_rejects_empty_and_dot_names(file_id: str) -> None:
    """
    Purpose: Edge case - empty, "." and ".." do not name a file inside the folder.
    Args:
        file_id: edge-case name.
    """
    assert process_controllers(project_id="1").is_safe_file_id(file_id=file_id) is False


@pytest.mark.parametrize("file_id", ["/etc/passwd", "../2/x.pdf", "..\\x.txt", "a/../../x.txt"])
def test_is_safe_file_id_rejects_paths(file_id: str) -> None:
    """
    Purpose: Error case - absolute paths and any separator are rejected.
    Args:
        file_id: unsafe value.
    """
    assert process_controllers(project_id="1").is_safe_file_id(file_id=file_id) is False


def test_is_safe_file_id_rejects_symlink_leaving_project(project_dir: Path, tmp_path: Path) -> None:
    """
    Purpose: Error case - a symlink inside the folder that points outside is rejected.
    Args:
        project_dir: project folder.
        tmp_path: per-test temp dir.
    """
    controller = process_controllers(project_id="1")
    outside = tmp_path / "outside.txt"
    outside.write_text("x")
    (project_dir / "link.txt").symlink_to(outside)

    assert controller.is_safe_file_id(file_id="link.txt") is False
