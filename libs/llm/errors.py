"""Custom exceptions for LLM module."""


class LLMError(Exception):
    """Base exception for LLM errors."""

    pass


class LLMConfigError(LLMError):
    """Configuration error (missing key, invalid model, etc.)."""

    pass


class LLMProviderError(LLMError):
    """Provider-specific error (API error, rate limit, etc.)."""

    pass


class LLMTimeoutError(LLMError):
    """Request timeout."""

    pass


class PromptError(Exception):
    """Base exception for prompt errors."""

    pass


class PromptNotFoundError(PromptError):
    """Prompt ID or version not found."""

    pass


class PromptRenderError(PromptError):
    """Error rendering prompt template (missing placeholders, etc.)."""

    pass
