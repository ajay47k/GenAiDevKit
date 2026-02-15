"""Environment check script to verify setup."""

import sys
import os
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from apps.api.app.core.config import get_settings


def check_environment():
    """Check if environment is properly configured."""
    settings = get_settings()
    checks = {
        "Environment loaded": True,
        "ENV set": settings.env is not None,
        "LOG_LEVEL set": settings.log_level is not None,
        "LLM Provider": settings.llm_provider,
        "Gemini Model": settings.gemini_model,
        "Gemini API Key present": bool(settings.gemini_api_key),
    }

    print("Environment Check")
    print("=" * 50)
    for check, result in checks.items():
        status = "✓" if result else "✗"
        print(f"{status} {check}: {result}")

    print("=" * 50)

    # Warnings
    if not settings.gemini_api_key:
        print(
            "⚠ Warning: GEMINI_API_KEY not set - will use mock LLM for testing"
        )

    return all(checks.values())


if __name__ == "__main__":
    success = check_environment()
    sys.exit(0 if success else 1)
