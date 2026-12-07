"""Tests for the LLM client against a mock endpoint."""

from __future__ import annotations

import json
import os

from conftest import MockHandler

from llm_ocr.client import LLMClient, LLMEndpointError
from llm_ocr.config import (
    DEFAULT_BASE_URL,
    DEFAULT_MODEL,
    DEFAULT_OUTPUT_DIR,
    DEFAULT_PROMPT,
    DEFAULT_TIMEOUT,
    Config,
)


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


def test_config_uses_defaults_when_no_env(monkeypatch):
    for var in ("LLM_OCR_BASE_URL", "LLM_OCR_MODEL", "LLM_OCR_PROMPT", "LLM_OCR_OUTPUT_DIR"):
        monkeypatch.delenv(var, raising=False)
    config = Config()
    assert config.base_url == DEFAULT_BASE_URL
    assert config.model == DEFAULT_MODEL
    assert config.prompt == DEFAULT_PROMPT
    assert config.output_dir == DEFAULT_OUTPUT_DIR
    assert config.timeout == DEFAULT_TIMEOUT
    assert config.endpoint == DEFAULT_BASE_URL.rstrip("/")


def test_config_resolves_env(monkeypatch):
    monkeypatch.setenv("LLM_OCR_BASE_URL", "http://custom:9999/v1")
    monkeypatch.setenv("LLM_OCR_MODEL", "custom-model")
    monkeypatch.setenv("LLM_OCR_PROMPT", "custom prompt")
    monkeypatch.setenv("LLM_OCR_OUTPUT_DIR", "./custom-out")
    config = Config()
    assert config.base_url == "http://custom:9999/v1"
    assert config.model == "custom-model"
    assert config.prompt == "custom prompt"
    assert config.output_dir == "./custom-out"


def test_config_cli_args_override_env(monkeypatch):
    monkeypatch.setenv("LLM_OCR_MODEL", "env-model")
    monkeypatch.setenv("LLM_OCR_OUTPUT_DIR", "env-out")
    config = Config(base_url="http://cli:80/v1", model=None, prompt=None, output_dir=None)
    assert config.base_url == "http://cli:80/v1"
    assert config.model == "env-model"
    assert config.output_dir == "env-out"
