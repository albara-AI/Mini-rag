"""Characterization tests for project_controllers."""
import os
from pathlib import Path

from app.controllers.project_controllers import project_controllers


def test_get_project_path_creates_folder(files_dir: Path) -> None:
    """
    Purpose: The project folder is created under file_dir and its path returned.
    Args:
        files_dir: temp dir fixture.
    """
    path = project_controllers().get_project_path(project_id="abc")

    assert path == os.path.join(str(files_dir), "abc")
    assert os.path.isdir(path)


def test_get_project_path_creates_folder_even_if_cwd_has_same_name(
    files_dir: Path, tmp_path: Path, monkeypatch
) -> None:
    """
    Purpose: A folder named like the project id in the CWD must not stop creation (fixed in B3).
    Args:
        files_dir: temp dir fixture.
        tmp_path: per-test temp dir used as CWD.
        monkeypatch: used to change the CWD.
    """
    work_dir = tmp_path / "cwd"
    (work_dir / "abc").mkdir(parents=True)
    monkeypatch.chdir(work_dir)

    path = project_controllers().get_project_path(project_id="abc")

    assert path == os.path.join(str(files_dir), "abc")
    assert os.path.isdir(path)


def test_get_project_path_existing_folder_is_reused(files_dir: Path) -> None:
    """
    Purpose: Calling twice returns the same path without errors.
    Args:
        files_dir: temp dir fixture.
    """
    first = project_controllers().get_project_path(project_id="abc")
    second = project_controllers().get_project_path(project_id="abc")

    assert first == second
