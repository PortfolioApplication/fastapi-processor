from datetime import date

from pydantic import BaseModel, ConfigDict, Field, model_validator


class certificateSchema(BaseModel):
    name: str = Field(..., min_length=2, max_length=150)
    issuer: str = Field(..., min_length=2, max_length=150)
    issue_date: date
    expire_date: date | None = None
    model_config = ConfigDict(extra="forbid")

    @model_validator(mode="after")
    def validate_dates(self):
        if self.expire_date and self.expire_date < self.issue_date:
            raise ValueError("expire_date cannot be earlier than issue_date")
        return self


class certificateCreateSchema(certificateSchema):
    pass


class certificateResponseSchema(certificateSchema):
    id: int
    user_id: int
    certificate_url: int | None = None
    certificate_access_url: str | None = None
    model_config = ConfigDict(from_attributes=True, extra="forbid")


class certificateDeleteSchema(BaseModel):
    message: str


class certificateUpdateSchema(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=150)
    issuer: str | None = Field(default=None, min_length=2, max_length=150)
    issue_date: date | None = None
    expire_date: date | None = None
    model_config = ConfigDict(extra="forbid")
