from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


class UsageData(BaseModel):
    """Token usage information."""

    input_tokens: Optional[int] = Field(None, description="Number of input tokens")
    output_tokens: Optional[int] = Field(None, description="Number of output tokens")


class LLMRequest(BaseModel):
    """Base LLM request model."""

    prompt: str = Field(..., description="The prompt text")
    system: Optional[str] = Field(None, description="System message")
    temperature: Optional[float] = Field(
        None,
        ge=0.0,
        le=2.0,
        description="Sampling temperature (0.0-2.0)",
    )
    max_tokens: Optional[int] = Field(None, description="Maximum output tokens")


class LLMResponse(BaseModel):
    """Base LLM response model."""

    output: str = Field(..., description="Generated output")
    model: str = Field(..., description="Model used")
    provider: str = Field(..., description="LLM provider")
    usage: UsageData = Field(..., description="Token usage")
    latency_ms: int = Field(..., description="Request latency in milliseconds")


class ChatRequest(BaseModel):
    """Chat endpoint request."""

    input: str = Field(..., description="User input")
    prompt_id: str = Field(
        default="chat/answer",
        description="Prompt registry ID (e.g., 'chat/answer')",
    )
    prompt_version: str = Field(
        default="v1",
        description="Prompt version (e.g., 'v1', 'v2')",
    )
    system: Optional[str] = Field(None, description="Override system message")
    temperature: Optional[float] = Field(
        None,
        ge=0.0,
        le=2.0,
        description="Override temperature",
    )


class ChatResponse(BaseModel):
    """Chat endpoint response."""

    output: str = Field(..., description="Generated response")
    model: str = Field(..., description="Model used")
    provider: str = Field(..., description="LLM provider")
    request_id: str = Field(..., description="Request tracking ID")
    usage: UsageData = Field(..., description="Token usage")
    latency_ms: int = Field(..., description="Request latency in milliseconds")
