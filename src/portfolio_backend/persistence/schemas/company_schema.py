from datetime import date

from pydantic import BaseModel, ConfigDict, Field, model_validator


class companySchema(BaseModel):
    company_name: str = Field(..., min_length=1, max_length=150)
    role: str = Field(..., min_length=1, max_length=150)
    active: bool = False
    startDate: date
    endDate: date | None = None  # None represents "Present" / current role
    model_config = ConfigDict(
        extra="forbid"
    )  # None represents "Present" / current role

    @model_validator(mode="after")
    def check_dates(self):
        if self.active and self.endDate is not None:
            raise ValueError("endDate must be None when active is True")
        if not self.active and self.endDate is None:
            raise ValueError("endDate is required when active is False")
        if self.endDate and self.endDate < self.startDate:
            raise ValueError("endDate cannot be earlier than startDate")
        return self


class companyCreateSchema(companySchema):
    pass


class companyResponseSchema(companySchema):
    id: int
    user_id: int
    company_logo: int | None = None
    company_logo_url: str | None = None
    model_config = ConfigDict(from_attributes=True, extra="forbid")


class companyDeleteSchema(BaseModel):
    message: str


class companyUpdateSchema(BaseModel):
    company_name: str | None = Field(default=None, min_length=1, max_length=150)
    role: str | None = Field(default=None, min_length=1, max_length=150)
    active: bool | None = None
    startDate: date | None = None
    endDate: date | None = None
    model_config = ConfigDict(extra="forbid")
