from pydantic import BaseModel, ConfigDict, Field


class companyProjectDescSchema(BaseModel):
    companyprojectId: int = Field(..., gt=0)
    sortDescription: str = Field(..., min_length=5, max_length=1000)


class companyProjectDescCreateSchema(companyProjectDescSchema):
    pass


class companyProjectDescResponseSchema(companyProjectDescSchema):
    id: int
    model_config = ConfigDict(from_attributes=True)


class companyProjectDescDeleteSchema(BaseModel):
    message: str


class companyProjectDescUpdateSchema(BaseModel):
    companyprojectId: int | None = Field(default=None, gt=0)
    sortDescription: str | None = Field(default=None, min_length=5, max_length=1000)
