import logging
from functools import lru_cache
from typing import BinaryIO, Literal
from uuid import uuid4

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

from portfolio_backend.core.config import settings
from portfolio_backend.error.exceptions.mediafile_exceptions import (
    CategoryException,
    ExtensionException,
    StorageException,
    userNotFoundException,
)

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def _get_s3_client():

    return boto3.client(
        "s3",
        region_name=settings.S3_REGION,
        aws_access_key_id=(
            settings.ACCESS_KEY_ID.get_secret_value()
            if settings.ACCESS_KEY_ID
            else None
        ),
        aws_secret_access_key=(
            settings.SECRET_ACCESS_KEY.get_secret_value()
            if settings.SECRET_ACCESS_KEY
            else None
        ),
        endpoint_url=settings.S3_ENDPOINT_URL,
        config=Config(
            signature_version="s3v4",
            connect_timeout=5,
            read_timeout=60,
            retries={
                "max_attempts": 3,
                "mode": "standard",
            },
        ),
    )


def generate_s3_key(
    user_id: int, category: Literal["img", "files"], extension: str
) -> str:
    if user_id <= 0:
        raise userNotFoundException("Invalid user")
    if category not in {"img", "files"}:
        raise CategoryException("Invalid Category")
    extension = extension.lower().lstrip(".")
    allowed_extension = {
        "img": {"jpg", "jpeg", "png", "webp"},
        "files": {"pdf"},
    }
    if extension not in allowed_extension[category]:
        raise ExtensionException(
            f"Extension '{extension}' is not allowed for category '{category}'"
        )
    filename = f"{uuid4()}.{extension}"
    return f"{user_id}/documents/{category}/{filename}"


def upload_file_to_s3(
    file: BinaryIO,
    object_key: str,
    content_type: str,
) -> str:

    try:
        client = _get_s3_client()

        # Ensure reading starts from the beginning
        file.seek(0)

        client.upload_fileobj(
            Fileobj=file,
            Bucket=settings.S3_BUCKET_NAME,
            Key=object_key,
            ExtraArgs={
                "ContentType": content_type,
            },
        )

        return object_key

    except (ClientError, BotoCoreError) as exc:
        logger.exception(
            "S3 upload failed for object: %s",
            object_key,
        )

        raise StorageException("Unable to upload file to storage") from exc


def generate_presigned_url(object_key: str) -> str:

    try:
        client = _get_s3_client()

        return client.generate_presigned_url(
            ClientMethod="get_object",
            Params={
                "Bucket": settings.S3_BUCKET_NAME,
                "Key": object_key,
            },
            ExpiresIn=settings.S3_PRESIGNED_URL_EXPIRY,
        )

    except (ClientError, BotoCoreError) as exc:
        logger.exception(
            "Failed to generate presigned URL for object: %s",
            object_key,
        )

        raise StorageException("Unable to generate file access URL") from exc


def delete_file_from_s3(object_key: str) -> None:

    try:
        client = _get_s3_client()

        client.delete_object(
            Bucket=settings.S3_BUCKET_NAME,
            Key=object_key,
        )

    except (ClientError, BotoCoreError) as exc:
        logger.exception(
            "S3 deletion failed for object: %s",
            object_key,
        )

        raise StorageException("Unable to delete file from storage") from exc
