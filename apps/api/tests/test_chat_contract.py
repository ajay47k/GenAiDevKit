"""Tests for chat endpoint contract and functionality."""

import pytest
from fastapi.testclient import TestClient

from apps.api.app.main import app


client = TestClient(app)


def test_chat_response_schema():
    """Test that chat endpoint returns correct response schema."""
    response = client.post(
        "/chat",
        json={
            "input": "Hello, how are you?",
            "prompt_id": "chat/answer",
            "prompt_version": "v1",
        },
    )

    assert response.status_code == 200
    data = response.json()

    # Check required fields
    assert "output" in data
    assert "model" in data
    assert "provider" in data
    assert "request_id" in data
    assert "usage" in data
    assert "latency_ms" in data

    # Check types
    assert isinstance(data["output"], str)
    assert isinstance(data["model"], str)
    assert isinstance(data["provider"], str)
    assert isinstance(data["request_id"], str)
    assert isinstance(data["latency_ms"], int)

    # Check usage schema
    assert isinstance(data["usage"], dict)
    assert "input_tokens" in data["usage"]
    assert "output_tokens" in data["usage"]


def test_chat_request_id_propagation():
    """Test that request_id is propagated in response."""
    custom_request_id = "test-chat-request-123"
    response = client.post(
        "/chat",
        json={
            "input": "Test input",
            "prompt_id": "chat/answer",
            "prompt_version": "v1",
        },
        headers={"X-Request-ID": custom_request_id},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["request_id"] == custom_request_id
    assert response.headers.get("X-Request-ID") == custom_request_id


def test_chat_with_override_temperature():
    """Test that temperature override is accepted."""
    response = client.post(
        "/chat",
        json={
            "input": "Generate creative text",
            "prompt_id": "chat/answer",
            "prompt_version": "v1",
            "temperature": 0.8,
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["output"]  # Should have some output


def test_chat_with_invalid_prompt_id():
    """Test that invalid prompt_id returns 404."""
    response = client.post(
        "/chat",
        json={
            "input": "Test",
            "prompt_id": "nonexistent/prompt",
            "prompt_version": "v1",
        },
    )

    assert response.status_code == 404


def test_chat_with_invalid_prompt_version():
    """Test that invalid prompt version returns 404."""
    response = client.post(
        "/chat",
        json={
            "input": "Test",
            "prompt_id": "chat/answer",
            "prompt_version": "v99",
        },
    )

    assert response.status_code == 404


def test_chat_output_non_empty():
    """Test that chat output is never empty."""
    response = client.post(
        "/chat",
        json={
            "input": "Who are you?",
            "prompt_id": "chat/answer",
            "prompt_version": "v1",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["output"]
    assert len(data["output"].strip()) > 0


def test_chat_default_prompt_version():
    """Test that prompt_version defaults to v1."""
    response = client.post(
        "/chat",
        json={
            "input": "Test",
            "prompt_id": "chat/answer",
            # prompt_version not specified
        },
    )

    assert response.status_code == 200


def test_chat_different_prompt_versions():
    """Test that different versions can be used."""
    # v1
    response_v1 = client.post(
        "/chat",
        json={
            "input": "What is AI?",
            "prompt_id": "chat/answer",
            "prompt_version": "v1",
        },
    )

    # v2
    response_v2 = client.post(
        "/chat",
        json={
            "input": "What is AI?",
            "prompt_id": "chat/answer",
            "prompt_version": "v2",
        },
    )

    assert response_v1.status_code == 200
    assert response_v2.status_code == 200

    # Outputs should both be non-empty
    assert response_v1.json()["output"]
    assert response_v2.json()["output"]


@pytest.mark.asyncio
def test_chat_latency_recorded():
    """Test that latency is recorded."""
    response = client.post(
        "/chat",
        json={
            "input": "Test",
            "prompt_id": "chat/answer",
            "prompt_version": "v1",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["latency_ms"] > 0
