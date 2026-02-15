"""Google Gemini LLM client implementation."""

import asyncio
import time
import logging
from typing import Optional

import google.generativeai as genai

from .client import BaseLLMClient, GenerateResult
from .errors import LLMConfigError, LLMProviderError, LLMTimeoutError
from .schemas import UsageData


logger = logging.getLogger(__name__)


class GeminiClient(BaseLLMClient):
    """Google Gemini API client."""

    def __init__(
        self,
        api_key: str,
        model: str = "gemini-1.5-flash",
        timeout_seconds: int = 60,
    ) -> None:
        """
        Initialize Gemini client.

        Args:
            api_key: Google Generative AI API key
            model: Gemini model ID
            timeout_seconds: Request timeout

        Raises:
            LLMConfigError: If api_key is missing
        """
        if not api_key:
            raise LLMConfigError("GEMINI_API_KEY is required")

        self.api_key = api_key
        self.model = model
        self.timeout_seconds = timeout_seconds

        # Configure Gemini API
        genai.configure(api_key=api_key)

    async def generate(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> GenerateResult:
        """
        Generate text using Gemini API.

        Args:
            prompt: Main prompt
            system: System context
            temperature: Sampling temperature
            max_tokens: Max output tokens

        Returns:
            GenerateResult with output and usage

        Raises:
            LLMProviderError: If API call fails
            LLMTimeoutError: If request times out
        """
        try:
            start_time = time.time()

            # Prepare model and generation config
            model = genai.GenerativeModel(
                self.model,
                system_instruction=system,
            )

            generation_config = {}
            if temperature is not None:
                generation_config["temperature"] = temperature
            if max_tokens is not None:
                generation_config["max_output_tokens"] = max_tokens

            # Call Gemini API (using asyncio to respect timeout)
            response = await asyncio.wait_for(
                asyncio.to_thread(
                    model.generate_content,
                    prompt,
                    generation_config=genai.types.GenerationConfig(
                        **generation_config
                    ) if generation_config else None,
                ),
                timeout=self.timeout_seconds,
            )

            latency_ms = int((time.time() - start_time) * 1000)

            # Extract usage info
            usage = UsageData(
                input_tokens=response.usage_metadata.prompt_token_count
                if response.usage_metadata
                else None,
                output_tokens=response.usage_metadata.candidates_token_count
                if response.usage_metadata
                else None,
            )

            if not response.text:
                raise LLMProviderError("Empty response from Gemini")

            return GenerateResult(
                text=response.text,
                model=self.model,
                provider="gemini",
                usage=usage,
                latency_ms=latency_ms,
            )

        except asyncio.TimeoutError:
            raise LLMTimeoutError(
                f"Gemini request exceeded {self.timeout_seconds} seconds"
            )
        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            raise LLMProviderError(f"Gemini API error: {str(e)}")

    def health_check(self) -> bool:
        """
        Check if Gemini is configured.

        Returns:
            True if api_key and model are set
        """
        return bool(self.api_key and self.model)
