from fastapi import FastAPI

from portfolio_backend.core.exception_handlers import register_exception_handlers
from portfolio_backend.routes.about_router import router as about_router
from portfolio_backend.routes.certificate_router import router as certificate_router
from portfolio_backend.routes.company_description_router import (
    router as company_description_router,
)
from portfolio_backend.routes.company_details_router import (
    router as company_details_router,
)
from portfolio_backend.routes.company_project_router import (
    router as company_project_router,
)
from portfolio_backend.routes.company_router import router as company_router
from portfolio_backend.routes.contact_router import router as contact_router
from portfolio_backend.routes.document_router import router as document_router
from portfolio_backend.routes.domain_router import router as domain_router
from portfolio_backend.routes.education_router import router as education_router
from portfolio_backend.routes.landingpage_router import router as landingpage_router
from portfolio_backend.routes.project_details_router import (
    router as project_details_router,
)
from portfolio_backend.routes.project_overview_router import (
    router as project_overview_router,
)
from portfolio_backend.routes.project_router import router as project_router
from portfolio_backend.routes.skill_router import router as skill_router
from portfolio_backend.routes.tech_stack_router import router as tech_stack_router
from portfolio_backend.routes.user_router import router as user_router
from portfolio_backend.routes.visibility_router import router as visibility_router

app = FastAPI(title="Portfolio Backend")

for router in (
    user_router,
    landingpage_router,
    about_router,
    certificate_router,
    company_router,
    company_description_router,
    company_project_router,
    company_details_router,
    contact_router,
    document_router,
    domain_router,
    education_router,
    project_router,
    project_details_router,
    project_overview_router,
    tech_stack_router,
    skill_router,
    visibility_router,
):
    app.include_router(router, prefix="/api/v1")

register_exception_handlers(app)
