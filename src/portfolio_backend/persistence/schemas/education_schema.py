from pydantic import BaseModel, ConfigDict, Field


class educationSchema(BaseModel):
    degree: str = Field(..., min_length=2, max_length=150)
    college: str = Field(..., min_length=2, max_length=200)
    passedout_year: str = Field(..., min_length=4, max_length=50)
    is_pursuing: bool = Field(default=False)


class educationCreateSchema(educationSchema):
    pass


class educationResponseSchema(educationSchema):
    id: int
    userId: int
    model_config = ConfigDict(from_attributes=True)


class educationDeleteSchema(BaseModel):
    message: str


class educationUpdateSchema(BaseModel):
    degree: str | None = Field(default=None, min_length=2, max_length=150)
    college: str | None = Field(default=None, min_length=2, max_length=200)
    passedout_year: str | None = Field(default=None, min_length=4, max_length=50)
    is_pursuing: bool | None = Field(default=None)
