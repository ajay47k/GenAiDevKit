"""Health check endpoint."""

from fastapi import APIRouter, Request

router = APIRouter(prefix="/health", tags=["health"])


@router.get("")
async def get_health(request: Request) -> dict:
    """
    Health check endpoint.

    Returns:
        {"status": "ok"}
    """
    return {
        "status": "ok",
        "request_id": getattr(request.state, "request_id", None),
    }
