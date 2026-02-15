"""FastAPI application factory."""

import logging
from typing import Callable

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from apps.api.app.core.config import get_settings
from apps.api.app.core.logging import setup_logging
from apps.api.app.middleware.request_id import RequestIDMiddleware
from apps.api.app.routes import health, chat


def create_app() -> FastAPI:
    """Create and configure FastAPI application."""
    settings = get_settings()

    # Setup logging
    logger = setup_logging(
        service_name=settings.service_name,
        log_level=settings.log_level,
        env=settings.env,
    )

    # Create FastAPI app
    app = FastAPI(
        title=settings.api_title,
        version="0.1.0",
        description="Production-grade GenAI starter kit",
    )

    # Add middleware
    app.add_middleware(RequestIDMiddleware)

    # Add request/response logging middleware
    @app.middleware("http")
    async def log_requests(request: Request, call_next: Callable) -> JSONResponse:
        """Log HTTP requests and responses."""
        request_id = getattr(request.state, "request_id", None)
        logger.debug(
            f"{request.method} {request.url.path}",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
            },
        )
        response = await call_next(request)
        return response

    # Include routers
    app.include_router(health.router)
    app.include_router(chat.router)

    # Health check on startup
    @app.on_event("startup")
    async def startup_event():
        logger.info(
            "GenAI API starting",
            extra={
                "service": settings.service_name,
                "env": settings.env,
                "llm_provider": settings.llm_provider,
                "llm_model": settings.gemini_model,
            },
        )

    @app.on_event("shutdown")
    async def shutdown_event():
        logger.info("GenAI API shutting down")

    return app


app = create_app()
