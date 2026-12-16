from pydantic import BaseModel, ConfigDict, EmailStr, Field, HttpUrl


class contactSchema(BaseModel):
    email: EmailStr
    linkedIn: HttpUrl | None = None
    github: HttpUrl | None = None
    phone: str = Field(..., min_length=10, max_length=10, pattern=r"^\d{10}$")


class contactCreateSchema(contactSchema):
    pass


class contactResponseSchema(contactSchema):
    id: int
    userId: int
    model_config = ConfigDict(from_attributes=True)


class contactDeleteSchema(BaseModel):
    message: str


class contactUpdateSchema(BaseModel):
    email: EmailStr | None = None
    linkedIn: HttpUrl | None = None
    github: HttpUrl | None = None
    phone: str | None = Field(
        default=None, min_length=10, max_length=10, pattern=r"^\d{10}$"
    )
