from pydantic import BaseModel, ConfigDict, Field


class projectOverviewSchema(BaseModel):
    desc: str = Field(..., min_length=5, max_length=1000)


class projectOverviewCreateSchema(projectOverviewSchema):
    pass


class projectOverviewResponseSchema(projectOverviewSchema):
    id: int
    projectId: int
    model_config = ConfigDict(from_attributes=True)


class projectOverviewDeleteSchema(BaseModel):
    message: str


class projectOverviewUpdateSchema(BaseModel):
    desc: str | None = Field(default=None, min_length=5, max_length=1000)
