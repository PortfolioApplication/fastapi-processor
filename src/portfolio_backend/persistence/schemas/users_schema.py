from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

ProfessionType = Literal[
    "Student",
    "Professional",
]


class userBaseSchema(BaseModel):
    email: EmailStr
    firstName: str = Field(..., min_length=1, max_length=100)
    lastName: str | None = Field(default=None, max_length=100)
    profession: ProfessionType


class userCreateSchema(userBaseSchema):
    password: str = Field(..., min_length=8, max_length=128)


class userResponseSchema(userBaseSchema):
    id: int
    emailverified: bool = False
    is_active: bool = True
    model_config = ConfigDict(from_attributes=True)


class userListResponseSchema(BaseModel):
    users: list[userResponseSchema]
    total: int
    limit: int
    page: int
    total_page: int


class userUpdateSchema(BaseModel):
    firstName: str | None = Field(default=None, min_length=1, max_length=100)
    lastName: str | None = Field(default=None, max_length=100)
    profession: ProfessionType | None = None

    @model_validator(mode="after")
    def validate_fields(self):
        for field in ("firstName", "profession"):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")
        return self


class userLoginSchema(BaseModel):
    email: EmailStr
    password: str


class tokenResponseSchema(BaseModel):
    access_token: str
    token_type: str = "bearer"
