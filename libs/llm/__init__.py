"""LLM module: provider-agnostic LLM wrapper and utilities."""

from .client import BaseLLMClient, GenerateResult
from .gemini_client import GeminiClient
from .prompts import Prompt, load_prompt
from .schemas import LLMRequest, LLMResponse, ChatRequest, ChatResponse, UsageData
from .errors import (
    LLMError,
    LLMConfigError,
    LLMProviderError,
    LLMTimeoutError,
    PromptError,
    PromptNotFoundError,
    PromptRenderError,
)


def create_llm_client(provider: str = "gemini", **kwargs: any) -> BaseLLMClient:
    """
    Factory function to create LLM client.

    Args:
        provider: Provider name (gemini, openai, anthropic)
        **kwargs: Provider-specific configuration

    Returns:
        Configured LLM client

    Raises:
        LLMConfigError: If provider is unknown or config is invalid
    """
    if provider == "gemini":
        return GeminiClient(
            api_key=kwargs.get("api_key", ""),
            model=kwargs.get("model", "gemini-1.5-flash"),
            timeout_seconds=kwargs.get("timeout_seconds", 60),
        )
    else:
        raise LLMConfigError(f"Unknown LLM provider: {provider}")


__all__ = [
    "BaseLLMClient",
    "GenerateResult",
    "GeminiClient",
    "Prompt",
    "load_prompt",
    "create_llm_client",
    "LLMRequest",
    "LLMResponse",
    "ChatRequest",
    "ChatResponse",
    "UsageData",
    "LLMError",
    "LLMConfigError",
    "LLMProviderError",
    "LLMTimeoutError",
    "PromptError",
    "PromptNotFoundError",
    "PromptRenderError",
]
