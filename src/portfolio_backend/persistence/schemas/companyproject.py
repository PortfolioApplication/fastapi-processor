from pydantic import BaseModel, ConfigDict, Field


class companyProjectSchema(BaseModel):
    projectName: str = Field(..., min_length=2, max_length=150)


class companyProjectCreateSchema(companyProjectSchema):
    pass


class companyProjectResponseSchema(companyProjectSchema):
    id: int
    company_id: int
    model_config = ConfigDict(from_attributes=True)


class companyProjectDeleteSchema(BaseModel):
    message: str


class companyProjectUpdateSchema(BaseModel):
    projectName: str | None = Field(default=None, min_length=2, max_length=150)
