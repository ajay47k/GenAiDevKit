"""Chat endpoint with prompt versioning and LLM integration."""

import logging
import time
from typing import Optional

from fastapi import APIRouter, Request, HTTPException

from libs.llm import (
    ChatRequest,
    ChatResponse,
    UsageData,
    load_prompt,
    create_llm_client,
    PromptNotFoundError,
    PromptRenderError,
    LLMError,
)
from apps.api.app.core.config import get_settings

router = APIRouter(prefix="/chat", tags=["chat"])
logger = logging.getLogger(__name__)

# Initialize LLM client
settings = get_settings()
llm_client = create_llm_client(
    provider=settings.llm_provider,
    api_key=settings.gemini_api_key,
    model=settings.gemini_model,
    timeout_seconds=settings.gemini_timeout_seconds,
)


@router.post("", response_model=ChatResponse)
async def chat(request: Request, body: ChatRequest) -> ChatResponse:
    """
    Chat endpoint with prompt versioning.

    Args:
        request: FastAPI request object
        body: ChatRequest with input and prompt configuration

    Returns:
        ChatResponse with output, model, provider, usage, and latency

    Raises:
        HTTPException: If prompt not found or LLM call fails
    """
    request_id = getattr(request.state, "request_id", None)
    start_time = time.time()

    try:
        # Load prompt from registry
        logger.info(
            f"Loading prompt {body.prompt_id} v{body.prompt_version}",
            extra={"request_id": request_id},
        )
        prompt = load_prompt(body.prompt_id, body.prompt_version)

        # Render prompt template
        rendered_prompt = prompt.render(input=body.input)
        logger.debug(
            f"Prompt rendered",
            extra={"request_id": request_id, "prompt_id": body.prompt_id},
        )

        # Prepare system message (override if provided)
        system_message = body.system or prompt.system

        # Call LLM
        logger.info(
            f"Calling LLM provider={settings.llm_provider} model={settings.gemini_model}",
            extra={"request_id": request_id},
        )
        result = await llm_client.generate(
            prompt=rendered_prompt,
            system=system_message,
            temperature=body.temperature,
        )

        latency_ms = int((time.time() - start_time) * 1000)

        # Build response
        response = ChatResponse(
            output=result.text,
            model=result.model,
            provider=result.provider,
            request_id=request_id,
            usage=result.usage,
            latency_ms=latency_ms,
        )

        logger.info(
            f"Chat request completed",
            extra={
                "request_id": request_id,
                "latency_ms": latency_ms,
                "provider": result.provider,
                "model": result.model,
                "input_tokens": result.usage.input_tokens,
                "output_tokens": result.usage.output_tokens,
            },
        )

        return response

    except PromptNotFoundError as e:
        logger.error(
            f"Prompt not found: {e}",
            extra={"request_id": request_id},
        )
        raise HTTPException(status_code=404, detail=str(e))

    except PromptRenderError as e:
        logger.error(
            f"Prompt render error: {e}",
            extra={"request_id": request_id},
        )
        raise HTTPException(status_code=400, detail=str(e))

    except LLMError as e:
        logger.error(
            f"LLM error: {e}",
            extra={"request_id": request_id},
        )
        raise HTTPException(status_code=500, detail=str(e))

    except Exception as e:
        logger.error(
            f"Unexpected error: {e}",
            extra={"request_id": request_id},
        )
        raise HTTPException(status_code=500, detail="Internal server error")
