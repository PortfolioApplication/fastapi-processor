from datetime import date

from pydantic import BaseModel, ConfigDict, Field, model_validator


class projectSchema(BaseModel):
    projectname: str = Field(..., min_length=2, max_length=150)
    Sortdesc: str = Field(..., min_length=10, max_length=800)
    gitlink: str = Field(min_length=10, max_length=800)
    startMonth: date
    endMonth: date
    isactive: bool = Field(default=False)

    @model_validator(mode="after")
    def validate_date(self):
        if self.startMonth > self.endMonth:
            raise ValueError("endMonth cannot be earlier than startMonth")
        return self

    model_config = ConfigDict(extra="forbid")


class projectCreateSchema(projectSchema):
    pass


class projectResponseSchema(projectSchema):
    id: int
    user_id: int
    coverimg: int | None = None
    coverimg_url: str | None = None
    model_config = ConfigDict(from_attributes=True, extra="forbid")


class projectDeleteSchema(BaseModel):
    message: str


class projectUpdateSchema(BaseModel):
    projectname: str | None = Field(default=None, min_length=2, max_length=150)
    Sortdesc: str | None = Field(default=None, min_length=10, max_length=800)
    gitlink: str | None = Field(default=None, min_length=10, max_length=800)
    startMonth: date | None = None
    endMonth: date | None = None
    isactive: bool | None = None
    model_config = ConfigDict(extra="forbid")
