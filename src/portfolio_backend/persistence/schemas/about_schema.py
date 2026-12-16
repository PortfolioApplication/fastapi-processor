from pydantic import BaseModel, ConfigDict, Field


# Step 1: Base fields
class aboutSchema(BaseModel):
    profintro: str = Field(..., min_length=10, max_length=1000)
    yearofexp: int = Field(..., ge=0, le=60)
    devintrest: str = Field(..., min_length=2, max_length=255)
    model_config = ConfigDict(extra="forbid")


# Step 2: Create schema
class aboutCreateSchema(aboutSchema):
    pass


# Step 3: Response schema
class aboutResponseSchema(aboutSchema):
    id: int
    userId: int
    abtimage: int | None = None
    abtimage_url: str | None = None
    model_config = ConfigDict(from_attributes=True, extra="forbid")


# Step 4: Delete response
class aboutDeleteResponse(BaseModel):
    message: str


# Step 5: Update schema
class aboutUpdateSchema(BaseModel):
    profintro: str | None = Field(default=None, min_length=10, max_length=1000)
    yearofexp: int | None = Field(default=None, ge=0, le=60)
    devintrest: str | None = Field(default=None, min_length=2, max_length=255)
    model_config = ConfigDict(extra="forbid")
