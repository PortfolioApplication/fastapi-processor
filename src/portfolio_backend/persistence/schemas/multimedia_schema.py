from datetime import datetime
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    field_validator,
    model_validator,
)

MediaCategoryType = Literal["img", "files"]

MediaStatusType = Literal[
    "pending",
    "ready",
    "failed",
    "deleting",
]

MediaContentType = Literal[
    "image/jpeg",
    "image/png",
    "image/webp",
    "application/pdf",
]

MediaModuleType = Literal[
    "landingpage",
    "about",
    "project",
    "company",
    "document",
    "certificate",
    "domain",
    "technical",
]


class multimediaSchema(BaseModel):
    original_filename: str = Field(..., min_length=1, max_length=255)

    content_type: MediaContentType
    file_size: int = Field(..., gt=0)
    category: MediaCategoryType
    module: MediaModuleType

    @field_validator("original_filename")
    @classmethod
    def validate_original_filename(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Original filename cannot be empty")
        return value

    @model_validator(mode="after")
    def validate_category(self):
        expected_category = "files" if self.content_type == "application/pdf" else "img"

        if self.category != expected_category:
            raise ValueError("Multimedia category does not match content type")

        return self

    @model_validator(mode="after")
    def validate_module_category(self):
        image_modules = {
            "landingpage",
            "about",
            "project",
            "company",
            "domain",
            "technical",
        }

        if self.module in image_modules and self.category != "img":
            raise ValueError(f"Module '{self.module}' only supports images")

        if self.module == "document" and self.category != "files":
            raise ValueError("Document module only supports PDF files")

        return self


class multimediaCreateSchema(multimediaSchema):
    userId: int = Field(..., gt=0)

    object_key: str = Field(..., min_length=1, max_length=1024)

    @field_validator("object_key")
    @classmethod
    def validate_object_key(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Object key cannot be empty")
        return value


class multimediaResponseSchema(multimediaSchema):
    id: int
    userId: int
    status: MediaStatusType
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class multimediaListSchema(BaseModel):
    multimedia: list[multimediaResponseSchema]
    total: int = Field(..., ge=0)
    limit: int = Field(..., gt=0)
    page: int = Field(..., gt=0)
    total_page: int = Field(..., ge=0)


class multimediaUrlSchema(BaseModel):
    id: int
    url: HttpUrl
    expires_in: int = Field(..., gt=0)


class multimediaDeleteSchema(BaseModel):
    message: str
