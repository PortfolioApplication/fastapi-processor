from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from portfolio_backend.daos import (
    AboutDao,
    CertificateDAO,
    CompanyDAO,
    CompanyProjectDAO,
    CompanyProjectDetailDAO,
    CompanySrtDescDAO,
    ContactDAO,
    DocumentDAO,
    DomainDAO,
    EducationDAO,
    LandingpageDAO,
    MultimediaDAO,
    ProjectDAO,
    ProjectDetailsDAO,
    ProjectOverviewDAO,
    ProjectTechStackDAO,
    SkillsDAO,
    UsersDao,
    VisibilityDAO,
)
from portfolio_backend.db.db import getDb
from portfolio_backend.service.about_service import AboutService
from portfolio_backend.service.certificate_service import CertificateService
from portfolio_backend.service.company_description_service import (
    CompanyDescriptionService,
)
from portfolio_backend.service.company_details_service import CompanyDetailsService
from portfolio_backend.service.company_project_service import CompanyProjectService
from portfolio_backend.service.company_service import CompanyService
from portfolio_backend.service.contact_service import ContactService
from portfolio_backend.service.document_service import DocumentService
from portfolio_backend.service.domain_service import DomainService
from portfolio_backend.service.education_service import EducationService
from portfolio_backend.service.landingpage_service import LandingPageService
from portfolio_backend.service.multimedia_service import MultimediaService
from portfolio_backend.service.project_details_service import ProjectDetailsService
from portfolio_backend.service.project_overview_service import ProjectOverviewService
from portfolio_backend.service.project_service import ProjectService
from portfolio_backend.service.skill_service import SkillService
from portfolio_backend.service.tech_stack_service import TechStackService
from portfolio_backend.service.user_service import UserService
from portfolio_backend.service.visibility_service import VisibilityService

DatabaseDependency = Annotated[Session, Depends(getDb)]


def get_about_service(db: DatabaseDependency) -> AboutService:
    return AboutService(AboutDao(db), get_multimedia_service(db))


def get_certificate_service(db: DatabaseDependency) -> CertificateService:
    return CertificateService(
        CertificateDAO(db),
        get_multimedia_service(db),
    )


def get_company_service(db: DatabaseDependency) -> CompanyService:
    return CompanyService(CompanyDAO(db), get_multimedia_service(db))


def get_company_description_service(
    db: DatabaseDependency,
) -> CompanyDescriptionService:
    return CompanyDescriptionService(CompanySrtDescDAO(db), CompanyDAO(db))


def get_company_project_service(db: DatabaseDependency) -> CompanyProjectService:
    return CompanyProjectService(CompanyProjectDAO(db), CompanyDAO(db))


def get_company_details_service(db: DatabaseDependency) -> CompanyDetailsService:
    return CompanyDetailsService(
        CompanyProjectDetailDAO(db), CompanyProjectDAO(db), CompanyDAO(db)
    )


def get_contact_service(db: DatabaseDependency) -> ContactService:
    return ContactService(ContactDAO(db))


def get_document_service(db: DatabaseDependency) -> DocumentService:
    return DocumentService(DocumentDAO(db), get_multimedia_service(db))


def get_domain_service(db: DatabaseDependency) -> DomainService:
    return DomainService(
        DomainDAO(db),
        get_multimedia_service(db),
        SkillsDAO(db),
    )


def get_education_service(db: DatabaseDependency) -> EducationService:
    return EducationService(EducationDAO(db))


def get_landingpage_service(db: DatabaseDependency) -> LandingPageService:
    return LandingPageService(
        LandingpageDAO(db),
        get_multimedia_service(db),
    )


def get_project_service(db: DatabaseDependency) -> ProjectService:
    return ProjectService(ProjectDAO(db), get_multimedia_service(db))


def get_project_details_service(db: DatabaseDependency) -> ProjectDetailsService:
    return ProjectDetailsService(ProjectDetailsDAO(db), ProjectDAO(db))


def get_project_overview_service(db: DatabaseDependency) -> ProjectOverviewService:
    return ProjectOverviewService(ProjectOverviewDAO(db), ProjectDAO(db))


def get_tech_stack_service(db: DatabaseDependency) -> TechStackService:
    return TechStackService(ProjectTechStackDAO(db), ProjectDAO(db))


def get_skill_service(db: DatabaseDependency) -> SkillService:
    return SkillService(
        SkillsDAO(db),
        DomainDAO(db),
        get_multimedia_service(db),
    )


def get_visibility_service(db: DatabaseDependency) -> VisibilityService:
    return VisibilityService(VisibilityDAO(db))


def get_user_service(db: DatabaseDependency) -> UserService:
    return UserService(
        UsersDao(db),
        get_multimedia_service(db),
    )


def get_multimedia_service(
    db: DatabaseDependency,
) -> MultimediaService:
    return MultimediaService(MultimediaDAO(db))
