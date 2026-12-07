"""Tests for the LLM client against a mock endpoint."""

from __future__ import annotations

import json

from conftest import MockHandler

from llm_ocr.client import LLMClient, LLMEndpointError


def test_describe_images_posts_openai_shape_payload(mock_endpoint):
    client = LLMClient(base_url=mock_endpoint, model="test-vision", timeout=10)
    uri = "data:image/png;base64:abcdef1234"
    text = client.describe_images([uri], prompt="Transcribe this image.")
    assert text == "EXTRACTED TEXT"

    path, body = MockHandler.requests[-1]
    assert path == "/chat/completions"
    payload = json.loads(body)
    assert payload["model"] == "test-vision"
    assert payload["stream"] is False

    content = payload["messages"][0]["content"]
    assert content[0] == {"type": "text", "text": "Transcribe this image."}
    assert content[1] == {"type": "image_url", "image_url": {"url": uri}}
    client.close()


def test_describe_images_multiple_images(mock_endpoint):
    client = LLMClient(base_url=mock_endpoint, timeout=10)
    uris = [
        "data:image/png;base64:aaaa",
        "data:image/jpeg;base64:bbbb",
    ]
    client.describe_images(uris, prompt="compare")
    payload = json.loads(MockHandler.requests[-1][1])
    images = [item for item in payload["messages"][0]["content"] if item["type"] == "image_url"]
    assert len(images) == 2
    client.close()


def test_endpoint_error_raises(mock_endpoint):
    MockHandler.fail = True
    client = LLMClient(base_url=mock_endpoint, timeout=10)
    try:
        try:
            client.describe_images(["data:image/png;base64:aaaa"])
        except LLMEndpointError as exc:
            assert "HTTP 500" in str(exc)
        else:
            raise AssertionError("expected LLMEndpointError")
    finally:
        client.close()
