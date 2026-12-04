"""Tests for the process_request schema limits (S11)."""
import pytest
from pydantic import ValidationError

from app.routers.schemes.data_schemes import process_request


def test_process_request_defaults_unchanged() -> None:
    """
    Purpose: Defaults stay chunck_size=100, overlap_size=20, do_reset=0.
    """
    request = process_request(file_id="a.txt")

    assert (request.chunck_size, request.overlap_size, request.do_reset) == (100, 20, 0)


def test_process_request_accepts_zero_overlap_and_max_length_id() -> None:
    """
    Purpose: Edge case - overlap 0 and a 255-character file id are valid.
    """
    request = process_request(file_id="a" * 255, chunck_size=1, overlap_size=0)

    assert request.overlap_size == 0


@pytest.mark.parametrize(
    "fields",
    [
        {"chunck_size": 0},
        {"chunck_size": -5},
        {"overlap_size": -1},
        {"chunck_size": 10, "overlap_size": 10},
        {"chunck_size": 10, "overlap_size": 20},
        {"file_id": "a" * 256},
    ],
)
def test_process_request_rejects_invalid_values(fields: dict) -> None:
    """
    Purpose: Error case - non-positive sizes, negative or too-large overlap and long ids are rejected.
    Args:
        fields: invalid field overrides.
    """
    with pytest.raises(ValidationError):
        process_request(**{"file_id": "a.txt", **fields})
