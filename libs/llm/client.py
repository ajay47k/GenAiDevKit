"""Provider-agnostic LLM client interface."""

import time
from abc import ABC, abstractmethod
from typing import Optional, Tuple
from dataclasses import dataclass

from .errors import LLMError
from .schemas import UsageData


@dataclass
class GenerateResult:
    """Result from LLM generation."""

    text: str
    model: str
    provider: str
    usage: UsageData
    latency_ms: int


class BaseLLMClient(ABC):
    """Abstract base class for LLM providers."""

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> GenerateResult:
        """
        Generate text using the LLM.

        Args:
            prompt: Main prompt text
            system: System message/context
            temperature: Sampling temperature
            max_tokens: Maximum output tokens

        Returns:
            GenerateResult with output and metadata

        Raises:
            LLMError: If generation fails
        """
        pass

    @abstractmethod
    def health_check(self) -> bool:
        """
        Check if provider is configured and accessible.

        Returns:
            True if healthy, False otherwise
        """
        pass
