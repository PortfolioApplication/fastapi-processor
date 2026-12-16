from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

DocumentTitleType = Literal[
    "Resume",
    "CV",
    "Cover Letter",
    "Other",
]


class documentSchema(BaseModel):
    title: DocumentTitleType
    custom_title: str | None = Field(default=None, min_length=2, max_length=150)
    visibility: bool | None = Field(default=False)
    model_config = ConfigDict(extra="forbid")

    @model_validator(mode="after")
    def validate_custom_title(self):
        if self.title == "Other" and not self.custom_title:
            raise ValueError("custom_title is required when title is 'Other'")
        if self.title != "Other":
            self.custom_title = (
                None  # Keep DB clean if a standard dropdown option was chosen
            )
        return self


class documentCreateSchema(documentSchema):
    pass


class documentResponseSchema(documentSchema):
    id: int
    userId: int
    document: int | None = None
    document_url: str | None = None
    model_config = ConfigDict(from_attributes=True, extra="forbid")


class documentDeleteSchema(BaseModel):
    message: str


class documentUpdateSchema(BaseModel):
    title: DocumentTitleType | None = None
    custom_title: str | None = Field(default=None, min_length=2, max_length=150)
    visibility: bool | None = None
    model_config = ConfigDict(extra="forbid")

    @model_validator(mode="after")
    def validate_update_custom_title(self):
        if self.title == "Other" and not self.custom_title:
            raise ValueError("custom_title is required when changing title to 'Other'")
        return self
