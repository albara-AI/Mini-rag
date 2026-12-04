"""Data controller: validation, naming, storage and asset records for uploaded files."""
from dataclasses import dataclass

from .base_controllers import base_controllers
from fastapi import UploadFile 
from app.models import responses_signal
import os
from .project_controllers import project_controllers
from app.helpers.config import Settings
from app.models import procces_enums
from app.helpers.constants import BYTES_PER_MB, DEFAULT_UPLOAD_FILE_NAME, LOGGER_NAME, PDF_CONTENT_TYPE, PDF_SIGNATURE
from app.models.assets_model import assets_model
from app.models.db_schemes.assite import Asset
from app.models.enums.AssetTypeEnum import AssetTypeEnum
from app.models.project_models import project_model
from bson.objectid import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase
import logging
import re

import aiofiles
from typing import cast

SUPPORTED_EXTENSIONS = {extension.value for extension in procces_enums}
logger = logging.getLogger(LOGGER_NAME)


@dataclass
class UploadResult:
    """
    Purpose: Outcome of an upload, independent of HTTP (the router maps it to a response).
    """

    is_success: bool
    signal: str
    file_id: str | None = None
    asset_id: str | None = None
    project_id: str | None = None


class data_controllers(base_controllers):
    """
    Purpose: Business logic for uploaded files (validation, safe unique names).
    """
    def __init__(self, settings: Settings | None = None, project_controller: project_controllers | None = None) -> None:
        """
        Purpose: Keep settings, the project folder helper and the MB-to-bytes factor used for size checks.
        Args:
            settings: injected settings; defaults to the cached get_settings().
            project_controller: helper that resolves project folders; a new one by default.
        """
        super().__init__(settings=settings)
        self.project_controller = project_controller or project_controllers(settings=self.app_settings)
        self.size_scale = BYTES_PER_MB
        
    def validate_upload_file(self, file : UploadFile) -> tuple[bool, str]:
        """
        Purpose: Decide whether an uploaded file may be stored.
        Args:
            file: uploaded file with client content type, name and size.
        Returns:
            (True, file_upload_success) when valid, otherwise (False, file_type_not_supported | file_size_exceeded).
        """
        if file.content_type not in self.app_settings.FILE_ALLOWED_TYPES:
            return False, responses_signal.FILE_TYPE_NOT_SUPPORTED.value

        if not self.has_supported_extension(file_name=file.filename or ""):
            return False, responses_signal.FILE_TYPE_NOT_SUPPORTED.value

        # Starlette always sets size for multipart uploads; cast keeps the old behavior (no None branch).
        if cast(int, file.size) > self.app_settings.FILE_MAX_SIZE * self.size_scale:
            return False, responses_signal.FILE_SIZE_EXCEEDED.value

        if file.content_type == PDF_CONTENT_TYPE and not self.has_pdf_signature(file=file):
            return False, responses_signal.FILE_TYPE_NOT_SUPPORTED.value

        return True, responses_signal.FILE_UPLOAD_SUCCESS.value

    def has_supported_extension(self, file_name: str) -> bool:
        """
        Purpose: Check the file name ends with an extension the processing step can load.
        Args:
            file_name: original client file name.
        Returns:
            True for extensions listed in procces_enums (case-insensitive), otherwise False.
        """
        return os.path.splitext(file_name)[-1].lower() in SUPPORTED_EXTENSIONS

    def has_pdf_signature(self, file: UploadFile) -> bool:
        """
        Purpose: Check the uploaded bytes really start with the PDF header, not just the client's content type.
        Args:
            file: uploaded file; its read position is restored to the start.
        Returns:
            True if the first bytes are "%PDF-", otherwise False.
        """
        header = file.file.read(len(PDF_SIGNATURE))
        file.file.seek(0)
        return header == PDF_SIGNATURE
    
    def generate_unique_filepath(self, orig_file_name: str, project_id: str) -> tuple[str, str]:
        """
        Purpose: Build a not-yet-used path "<random>_<clean name>" inside the project folder.
        Args:
            orig_file_name: client file name.
            project_id: project the file belongs to (folder is created if missing).
        Returns:
            (absolute file path, file id) where file id is the stored file name.
        """
        random_key = self.generate_random_string()
        project_path = self.project_controller.get_project_path(project_id=project_id)
        cleaned_file_name = self.get_clean_file_name(orig_file_name=orig_file_name)
        file_id = self.build_file_id(random_key=random_key, cleaned_file_name=cleaned_file_name)

        # Random keys can collide; retry so an existing upload is never overwritten.
        while os.path.exists(os.path.join(project_path, file_id)):
            file_id = self.build_file_id(random_key=self.generate_random_string(), cleaned_file_name=cleaned_file_name)

        return os.path.join(project_path, file_id), file_id

    async def save_uploaded_file(self, file: UploadFile, file_path: str) -> bool:
        """
        Purpose: Stream an uploaded file to disk in FILE_DEFAULT_CHUNK_SIZE pieces.
        Args:
            file: uploaded file to read.
            file_path: destination path (from generate_unique_filepath).
        Returns:
            True when the whole file was written, False if reading or writing failed (the error is logged).
        """
        try:
            async with aiofiles.open(file_path, "wb") as destination:
                while chunk := await file.read(self.app_settings.FILE_DEFAULT_CHUNK_SIZE):
                    await destination.write(chunk)
        except Exception as error:
            logger.error(f"Error while uploading file: {error}")
            return False
        return True

    async def upload_project_file(self, db_client: AsyncIOMotorDatabase, project_id: str, file: UploadFile) -> UploadResult:
        """
        Purpose: Full upload use case - ensure the project, validate, save to disk and record the asset.
        Args:
            db_client: Mongo database handle.
            project_id: validated public project id.
            file: uploaded file.
        Returns:
            UploadResult with is_success False and the failure signal, or the stored ids on success.
        """
        project_repository = await project_model.create_instance(db_client=db_client)
        project = await project_repository.get_project_or_create_one(project_id=project_id)

        is_valid, signal = self.validate_upload_file(file=file)
        if not is_valid:
            return UploadResult(is_success=False, signal=signal)

        file_path, file_id = self.generate_unique_filepath(
            orig_file_name=file.filename or DEFAULT_UPLOAD_FILE_NAME, project_id=project_id
        )
        if not await self.save_uploaded_file(file=file, file_path=file_path):
            return UploadResult(is_success=False, signal=responses_signal.FILE_UPLOAD_FAILED.value)

        asset = await self.create_file_asset(
            db_client=db_client, project_object_id=cast(ObjectId, project.id), file_id=file_id, file_path=file_path
        )
        return UploadResult(
            is_success=True,
            signal=responses_signal.FILE_UPLOAD_SUCCESS.value,
            file_id=file_id,
            asset_id=str(asset.id),
            project_id=str(project.id),
        )

    async def create_file_asset(
        self, db_client: AsyncIOMotorDatabase, project_object_id: ObjectId, file_id: str, file_path: str
    ) -> Asset:
        """
        Purpose: Record a saved file as a "file" asset of its project.
        Args:
            db_client: Mongo database handle.
            project_object_id: Mongo id of the owning project.
            file_id: stored file name.
            file_path: path on disk (used for the size).
        Returns:
            The stored Asset with its id.
        Raises:
            pymongo.errors.DuplicateKeyError: if the project already has an asset with this name.
        """
        asset_repository = await assets_model.create_instance(db_client=db_client)
        asset = Asset(
            asset_project_id=project_object_id,
            asset_type=AssetTypeEnum.FILE.value,
            asset_name=file_id,
            asset_size=os.path.getsize(file_path),
        )
        return await asset_repository.create_project(asset=asset)

    def build_file_id(self, random_key: str, cleaned_file_name: str) -> str:
        """
        Purpose: Join a random key and a cleaned name into the stored file name.
        Args:
            random_key: unique random prefix.
            cleaned_file_name: output of get_clean_file_name.
        Returns:
            "<random_key>_<cleaned_file_name>".
        """
        return f"{random_key}_{cleaned_file_name}"

    def get_clean_file_name(self, orig_file_name: str) -> str:

        # remove any special characters, except underscore and .
        """
        Purpose: Strip every character except word characters and dots from a file name.
        Args:
            orig_file_name: client file name.
        Returns:
            Cleaned name (spaces and symbols removed, Unicode letters kept).
        """
        cleaned_file_name = re.sub(r'[^\w.]', '', orig_file_name.strip())

        return cleaned_file_name