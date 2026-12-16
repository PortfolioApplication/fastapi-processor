from dataclasses import dataclass
from typing import Literal

import filetype
from fastapi import UploadFile
from PIL import Image, UnidentifiedImageError
from pypdf import PdfReader
from pypdf.errors import PdfReadError

from portfolio_backend.core.config import settings
from portfolio_backend.error.exceptions.mediafile_exceptions import (
    EmptyFileException,
    FileTooLargeException,
    InvalidFileException,
    UnsupportedFileTypeException,
)

ALLOWED_MIME_TYPES = {
    "image/jpeg": {
        "category": "img",
        "extension": "jpg",
    },
    "image/png": {
        "category": "img",
        "extension": "png",
    },
    "image/webp": {
        "category": "img",
        "extension": "webp",
    },
    "application/pdf": {
        "category": "files",
        "extension": "pdf",
    },
}


@dataclass(frozen=True, slots=True)
class ValidatedMedia:
    original_filename: str
    file_size: int
    content_type: str
    category: Literal["img", "files"]
    extension: str


def validatefile(file: UploadFile) -> int:
    try:
        # move pointer to the end
        file.file.seek(0, 2)
        # get total file size
        file_size = file.file.tell()
    finally:
        # after that we have to reset that pointer to the begining
        file.file.seek(0)
    if file_size == 0:
        raise EmptyFileException("Uploaded file is empty")
    if file_size > settings.MAX_UPLOAD_SIZE_BYTES:
        raise FileTooLargeException("File exceeds the maximum allowed upload size")
    return file_size


def validate_file_type(file: UploadFile) -> tuple[str, str, str]:
    try:
        # ensure the file pointer is 0
        file.file.seek(0)
        # then read the file
        header = file.file.read(261)
        # detect the file
        kind = filetype.guess(header)
    finally:
        file.file.seek(0)
    if kind is None:
        raise UnsupportedFileTypeException("Unable to identify file type")
    if kind.mime not in ALLOWED_MIME_TYPES:
        raise UnsupportedFileTypeException("Uploaded file type is not supported")
    media_type = ALLOWED_MIME_TYPES[kind.mime]
    return (
        kind.mime,
        media_type["category"],
        media_type["extension"],
    )


def validate_image(file: UploadFile) -> None:

    try:
        file.file.seek(0)

        with Image.open(
            file.file,
            formats=["JPEG", "PNG", "WEBP"],
        ) as image:
            width, height = image.size

            # Protect against excessive memory consumption
            if width * height > settings.MAX_IMAGE_PIXELS:
                raise InvalidFileException(
                    "Image exceeds the maximum allowed pixel count"
                )

            # Reject animated images for now
            if getattr(image, "is_animated", False):
                raise InvalidFileException("Animated images are not supported")

            # Verify image integrity
            image.verify()

        # Reset pointer after verification
        file.file.seek(0)

        # Reopen and decode the image
        with Image.open(
            file.file,
            formats=["JPEG", "PNG", "WEBP"],
        ) as image:
            image.load()

    except Image.DecompressionBombError as exc:
        raise InvalidFileException("Image exceeds safe processing limits") from exc

    except (
        UnidentifiedImageError,
        OSError,
        SyntaxError,
        ValueError,
    ) as exc:
        raise InvalidFileException("Uploaded image is corrupted or invalid") from exc

    finally:
        file.file.seek(0)


def validate_pdf(file: UploadFile) -> None:

    try:
        # Reset file pointer
        file.file.seek(0)

        # Read PDF structure
        reader = PdfReader(
            file.file,
            strict=True,
        )

        # Reject encrypted PDFs
        if reader.is_encrypted:
            raise InvalidFileException("Password-protected PDF files are not supported")

        # Get total number of pages
        page_count = len(reader.pages)

        # Reject PDFs without pages
        if page_count == 0:
            raise InvalidFileException("PDF document contains no pages")

        # Validate maximum page count
        if page_count > settings.MAX_PDF_PAGES:
            raise InvalidFileException("PDF exceeds the maximum allowed page count")

        # Access each page to check basic page structure
        for page in reader.pages:
            _ = page.mediabox

    except (PdfReadError, OSError, ValueError) as exc:
        raise InvalidFileException("Uploaded PDF is corrupted or invalid") from exc

    finally:
        # Reset pointer for S3 upload
        file.file.seek(0)


def validate_multimedia(file: UploadFile) -> ValidatedMedia:

    # Step 1: Validate file size
    file_size = validatefile(file)

    # Step 2: Detect actual file type
    content_type, category, extension = validate_file_type(file)

    # Step 3: Validate actual file content
    if category == "img":
        validate_image(file)

    elif category == "files":
        validate_pdf(file)

    else:
        raise UnsupportedFileTypeException("Unsupported multimedia category")

    # Step 4: Return validated metadata
    return ValidatedMedia(
        original_filename=file.filename or f"upload.{extension}",
        file_size=file_size,
        content_type=content_type,
        category=category,
        extension=extension,
    )
