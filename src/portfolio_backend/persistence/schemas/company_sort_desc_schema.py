from pydantic import BaseModel, ConfigDict, Field


class companySortDescSchema(BaseModel):
    company_id: int = Field(..., gt=0)
    sortDesc: str = Field(..., min_length=5, max_length=1000)


class companySortDescCreateSchema(companySortDescSchema):
    pass


class companySortDescResponseSchema(companySortDescSchema):
    id: int
    model_config = ConfigDict(from_attributes=True)


class companySortDescDeleteSchema(BaseModel):
    message: str


class companySortDescUpdateSchema(BaseModel):
    company_id: int | None = Field(default=None, gt=0)
    sortDesc: str | None = Field(default=None, min_length=5, max_length=1000)
