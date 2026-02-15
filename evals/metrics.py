"""Evaluation metrics."""

from typing import List, Dict, Any


def metric_contains(output: str, expected_contains: List[str]) -> bool:
    """
    Check if output contains all expected substrings.

    Args:
        output: Generated output
        expected_contains: List of expected substrings

    Returns:
        True if all substrings found
    """
    return all(substr.lower() in output.lower() for substr in expected_contains)


def metric_non_empty(output: str) -> bool:
    """
    Check if output is non-empty.

    Args:
        output: Generated output

    Returns:
        True if output is not empty
    """
    return bool(output and output.strip())


def compute_metrics(output: str, expected_contains: List[str] = None) -> Dict[str, bool]:
    """
    Compute evaluation metrics for an output.

    Args:
        output: Generated output
        expected_contains: Optional list of expected substrings

    Returns:
        Dictionary of metric results
    """
    metrics = {
        "non_empty": metric_non_empty(output),
    }

    if expected_contains:
        metrics["contains_expected"] = metric_contains(output, expected_contains)

    return metrics
