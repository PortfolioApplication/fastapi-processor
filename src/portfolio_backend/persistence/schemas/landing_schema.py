from pydantic import BaseModel, ConfigDict, Field

# step1:declare fields


class landingSchema(BaseModel):
    name: str = Field(..., min_length=2, max_length=100, examples=["Halith"])
    designation: str = Field(..., min_length=2, max_length=100, examples=["Mern Dev"])
    preview: str = Field(
        ..., min_length=2, max_length=100, examples=["sort Description"]
    )
    model_config = ConfigDict(extra="forbid")


# step 2 create class


class landingPageCreateSchema(landingSchema):
    pass


# step 3: response class


class landingPageResponseSchema(landingSchema):
    id: int
    userId: int
    profile: int | None = None
    profile_url: str | None = None
    model_config = ConfigDict(from_attributes=True, extra="forbid")


# step 4: delete class
class landingPageDeleteSchema(BaseModel):
    message: str


# step 5: update schema:


class landingPageUpdateSchema(BaseModel):
    name: str | None = None
    designation: str | None = None
    preview: str | None = None
    model_config = ConfigDict(extra="forbid")
