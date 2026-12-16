from pydantic import BaseModel, ConfigDict, Field


class technicalSchema(BaseModel):
    domain_id: int = Field(..., gt=0)
    techskill: str = Field(..., min_length=1, max_length=100)
    model_config = ConfigDict(extra="forbid")


class technicalCreateSchema(technicalSchema):
    pass


class technicalResponseSchema(technicalSchema):
    id: int
    coverimg: int | None = None
    coverimg_url: str | None = None
    model_config = ConfigDict(from_attributes=True, extra="forbid")


class technicalDeleteSchema(BaseModel):
    message: str


class technicalUpdateSchema(BaseModel):
    domain_id: int | None = Field(default=None, gt=0)
    techskill: str | None = Field(default=None, min_length=1, max_length=100)
    model_config = ConfigDict(extra="forbid")
