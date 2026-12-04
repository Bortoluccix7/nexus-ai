
from fastapi import FastAPI

from app.core.config import settings

from app.api.routes import (
    health,
    auth,
    companies,
    assistants,
    chat,
    knowledge,
    conversations
)


app = FastAPI(
    title=settings.APP_NAME,
    description="Plataforma de assistentes inteligentes personalizados.",
    version="0.1.0",
    debug=settings.DEBUG
)


app.include_router(
    health.router,
    prefix="/api/v1/health",
    tags=["Health"]
)

app.include_router(
    auth.router,
    prefix="/api/v1/auth",
    tags=["Authentication"]
)

app.include_router(
    companies.router,
    prefix="/api/v1/companies",
    tags=["Companies"]
)

app.include_router(
    assistants.router,
    prefix="/api/v1",
    tags=["Assistants"]
)

app.include_router(
    chat.router,
    prefix="/api/v1",
    tags=["Chat"]
)

app.include_router(
    knowledge.router,
    prefix="/api/v1",
    tags=["Knowledge"]
)

app.include_router(
    conversations.router,
    prefix="/api/v1",
    tags=["Conversations"]
)
