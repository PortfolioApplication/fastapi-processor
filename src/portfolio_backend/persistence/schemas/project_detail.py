from pydantic import BaseModel, ConfigDict, Field


class projectDetailSchema(BaseModel):
    Title: str = Field(..., min_length=2, max_length=200)
    detailsdescription: str = Field(..., min_length=10, max_length=5000)


class projectDetailCreateSchema(projectDetailSchema):
    pass


class projectDetailResponseSchema(projectDetailSchema):
    id: int
    projectId: int
    model_config = ConfigDict(from_attributes=True)


class projectDetailDeleteSchema(BaseModel):
    message: str


class projectDetailUpdateSchema(BaseModel):
    projectId: int | None = Field(default=None, gt=0)
    Title: str | None = Field(default=None, min_length=2, max_length=200)
    detailsdescription: str | None = Field(default=None, min_length=10, max_length=5000)
