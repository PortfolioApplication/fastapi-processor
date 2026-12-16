from pydantic import BaseModel, ConfigDict, Field


class projectTechstackSchema(BaseModel):
    techStack: str = Field(..., min_length=1, max_length=100)


class projectTechstackCreateSchema(projectTechstackSchema):
    pass


class projectTechstackResponseSchema(projectTechstackSchema):
    id: int
    projectId: int
    model_config = ConfigDict(from_attributes=True)


class projectTechstackDeleteSchema(BaseModel):
    message: str


class projectTechstackUpdateSchema(BaseModel):
    techStack: str | None = Field(default=None, min_length=1, max_length=100)
