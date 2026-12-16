from pydantic import BaseModel, ConfigDict


class visibilitySchema(BaseModel):
    show_landing: bool = True
    show_about: bool = True
    show_company: bool = False  # Freshers can keep False; experienced users toggle True
    show_skills: bool = True  # Controls Domains & Technical Skills section
    show_projects: bool = True  # Controls Personal Projects section
    show_education: bool = True
    show_documents: bool = True
    show_certificates: bool = True
    show_contact: bool = True


class visibilityCreateSchema(visibilitySchema):
    pass


class visibilityResponseSchema(visibilitySchema):
    id: int
    userId: int
    model_config = ConfigDict(from_attributes=True)


class visibilityUpdateSchema(BaseModel):
    show_landing: bool | None = None
    show_about: bool | None = None
    show_company: bool | None = None
    show_skills: bool | None = None
    show_projects: bool | None = None
    show_education: bool | None = None
    show_documents: bool | None = None
    show_certificates: bool | None = None
    show_contact: bool | None = None
