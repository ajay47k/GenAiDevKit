"""Prompt registry and loader with versioning support."""

import logging
import re
from pathlib import Path
from typing import Optional, Dict, Any
from dataclasses import dataclass

import yaml

from .errors import PromptNotFoundError, PromptRenderError


logger = logging.getLogger(__name__)

# Prompt directory (relative to this module)
PROMPTS_DIR = Path(__file__).parent.parent.parent / "prompts"


@dataclass
class Prompt:
    """Loaded prompt with metadata."""

    id: str
    version: str
    system: Optional[str]
    template: str
    output_schema: Optional[Dict[str, Any]]

    def render(self, **kwargs: Any) -> str:
        """
        Render prompt template with provided values.

        Args:
            **kwargs: Values for template placeholders

        Returns:
            Rendered prompt text

        Raises:
            PromptRenderError: If required placeholders are missing
        """
        try:
            # Find all placeholders in template
            placeholders = set(re.findall(r"\{(\w+)\}", self.template))
            provided_keys = set(kwargs.keys())

            missing = placeholders - provided_keys
            if missing:
                raise PromptRenderError(
                    f"Missing required placeholders: {missing}"
                )

            return self.template.format(**kwargs)
        except KeyError as e:
            raise PromptRenderError(f"Missing placeholder: {e}")


def load_prompt(prompt_id: str, version: str) -> Prompt:
    """
    Load prompt from registry.

    Args:
        prompt_id: Prompt ID like 'chat/answer'
        version: Version like 'v1'

    Returns:
        Loaded Prompt object

    Raises:
        PromptNotFoundError: If prompt file not found
    """
    # Convert prompt_id to file path
    # chat/answer -> prompts/chat/answer_v1.yaml
    parts = prompt_id.split("/")
    if len(parts) != 2:
        raise PromptNotFoundError(f"Invalid prompt_id format: {prompt_id}")

    category, name = parts
    prompt_file = PROMPTS_DIR / category / f"{name}_{version}.yaml"

    if not prompt_file.exists():
        raise PromptNotFoundError(
            f"Prompt not found: {prompt_id} v{version} at {prompt_file}"
        )

    try:
        with open(prompt_file, "r") as f:
            data = yaml.safe_load(f)

        return Prompt(
            id=data.get("id", prompt_id),
            version=data.get("version", version),
            system=data.get("system"),
            template=data.get("template", ""),
            output_schema=data.get("output_schema"),
        )
    except Exception as e:
        logger.error(f"Failed to load prompt {prompt_id} v{version}: {e}")
        raise PromptNotFoundError(
            f"Failed to load prompt {prompt_id} v{version}: {e}"
        )
