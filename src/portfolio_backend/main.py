from fastapi import FastAPI

from portfolio_backend.core.exception_handlers import register_exception_handlers
from portfolio_backend.routes.api_router import api_router

app = FastAPI(title="Portfolio Backend")

app.include_router(api_router)

register_exception_handlers(app)