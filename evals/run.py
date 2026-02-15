"""Evaluation harness for GenAI API."""

import asyncio
import json
import logging
import os
import sys
from pathlib import Path
from typing import List, Dict, Any

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from libs.llm import (
    load_prompt,
    create_llm_client,
    BaseLLMClient,
    GenerateResult,
)
from libs.llm.schemas import UsageData
from evals.metrics import compute_metrics


logger = logging.getLogger(__name__)


class MockLLMClient(BaseLLMClient):
    """Mock LLM client for testing without API calls."""

    def __init__(self):
        self.model = "mock-model"

    async def generate(self, prompt: str, system: str = None, temperature: float = None, max_tokens: int = None) -> GenerateResult:
        """Generate deterministic mock response."""
        # Mock responses based on keywords in prompt
        mock_responses = {
            "machine learning": "Machine learning is a subset of artificial intelligence that enables systems to learn from data. Key algorithms include neural networks, decision trees, and support vector machines.",
            "coffee": "To make coffee, heat water to 195-205°F, add ground coffee beans to a filter, pour hot water over the grounds, and wait 4-5 minutes. Use a coffee-to-water ratio of about 1:15.",
            "python": "Python programming is a popular high-level programming language known for its simplicity and readability. It supports multiple programming paradigms including object-oriented, functional, and procedural programming.",
        }

        # Find matching response based on prompt content
        response_text = "This is a mock response."
        for keyword, response in mock_responses.items():
            if keyword.lower() in prompt.lower():
                response_text = response
                break

        return GenerateResult(
            text=response_text,
            model=self.model,
            provider="mock",
            usage=UsageData(input_tokens=10, output_tokens=50),
            latency_ms=100,
        )

    def health_check(self) -> bool:
        return True


def get_llm_client() -> BaseLLMClient:
    """Get LLM client (mock or real based on API key)."""
    from apps.api.app.core.config import get_settings

    settings = get_settings()

    if not settings.gemini_api_key:
        logger.info("No GEMINI_API_KEY found, using mock LLM client")
        return MockLLMClient()

    return create_llm_client(
        provider=settings.llm_provider,
        api_key=settings.gemini_api_key,
        model=settings.gemini_model,
        timeout_seconds=settings.gemini_timeout_seconds,
    )


async def run_eval(dataset_path: str = None) -> Dict[str, Any]:
    """
    Run evaluation harness.

    Args:
        dataset_path: Path to JSONL dataset

    Returns:
        Dictionary with evaluation results
    """
    if dataset_path is None:
        dataset_path = str(Path(__file__).parent / "datasets" / "smoke_chat.jsonl")

    logger.info(f"Loading dataset: {dataset_path}")

    if not Path(dataset_path).exists():
        logger.error(f"Dataset not found: {dataset_path}")
        return {
            "pass_rate": 0.0,
            "total_cases": 0,
            "passed": 0,
            "failed": 0,
            "failures": ["Dataset file not found"],
        }

    # Load dataset
    test_cases = []
    with open(dataset_path, "r") as f:
        for line in f:
            if line.strip():
                test_cases.append(json.loads(line))

    logger.info(f"Loaded {len(test_cases)} test cases")

    # Get LLM client
    llm_client = get_llm_client()

    # Run evaluations
    results = {
        "pass_rate": 0.0,
        "total_cases": len(test_cases),
        "passed": 0,
        "failed": 0,
        "failures": [],
        "cases": [],
    }

    for i, case in enumerate(test_cases):
        try:
            # Load prompt
            prompt = load_prompt(case["prompt_id"], case["prompt_version"])

            # Render prompt
            rendered_prompt = prompt.render(input=case["input"])

            # Call LLM
            result = await llm_client.generate(
                prompt=rendered_prompt,
                system=prompt.system,
            )

            # Compute metrics
            metrics = compute_metrics(
                result.text,
                expected_contains=case.get("expected_contains", []),
            )

            # Check if passed
            passed = all(metrics.values())

            case_result = {
                "case_index": i,
                "input": case["input"],
                "output": result.text[:100],  # Truncate for logging
                "metrics": metrics,
                "passed": passed,
            }
            results["cases"].append(case_result)

            if passed:
                results["passed"] += 1
            else:
                results["failed"] += 1
                results["failures"].append(f"Case {i}: {metrics}")

            logger.info(
                f"Case {i}: {'PASS' if passed else 'FAIL'} - {metrics}",
            )

        except Exception as e:
            logger.error(f"Error evaluating case {i}: {e}")
            results["failed"] += 1
            results["failures"].append(f"Case {i}: {str(e)}")
            case_result = {
                "case_index": i,
                "input": case.get("input"),
                "output": None,
                "metrics": None,
                "passed": False,
                "error": str(e),
            }
            results["cases"].append(case_result)

    # Compute overall pass rate
    if results["total_cases"] > 0:
        results["pass_rate"] = results["passed"] / results["total_cases"]

    logger.info(
        f"Evaluation complete: {results['passed']}/{results['total_cases']} passed ({results['pass_rate']:.1%})"
    )

    return results


def main():
    """CLI entry point for evaluation harness."""
    import argparse

    parser = argparse.ArgumentParser(description="Run evaluation harness")
    parser.add_argument(
        "--dataset",
        type=str,
        default=None,
        help="Path to JSONL dataset",
    )
    parser.add_argument(
        "--log-level",
        type=str,
        default="INFO",
        help="Logging level",
    )

    args = parser.parse_args()

    # Setup logging
    logging.basicConfig(
        level=getattr(logging, args.log_level.upper()),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    # Run evaluation
    results = asyncio.run(run_eval(dataset_path=args.dataset))

    # Print results
    print("\n" + "=" * 60)
    print("EVALUATION RESULTS")
    print("=" * 60)
    print(f"Total cases: {results['total_cases']}")
    print(f"Passed: {results['passed']}")
    print(f"Failed: {results['failed']}")
    print(f"Pass rate: {results['pass_rate']:.1%}")

    if results["failures"]:
        print("\nFailures:")
        for failure in results["failures"]:
            print(f"  - {failure}")

    print("=" * 60)

    # Exit with appropriate code
    sys.exit(0 if results["pass_rate"] == 1.0 else 1)


if __name__ == "__main__":
    main()
