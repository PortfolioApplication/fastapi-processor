from pydantic import BaseModel, ConfigDict, Field


class domainSchema(BaseModel):
    domain: str = Field(..., min_length=2, max_length=100)
    model_config = ConfigDict(extra="forbid")


class domainCreateSchema(domainSchema):
    pass


class domainResponseSchema(domainSchema):
    id: int
    userId: int
    coverimg: int | None = None
    coverimg_url: str | None = None
    model_config = ConfigDict(from_attributes=True, extra="forbid")


class domainDeleteSchema(BaseModel):
    message: str


class domainUpdateSchema(BaseModel):
    domain: str | None = Field(default=None, min_length=2, max_length=100)
    model_config = ConfigDict(extra="forbid")
