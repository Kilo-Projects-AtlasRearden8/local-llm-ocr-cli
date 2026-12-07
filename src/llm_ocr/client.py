"""HTTP client for a local multimodal LLM behind an OpenAI-compatible endpoint."""

from __future__ import annotations

import httpx

from .config import DEFAULT_BASE_URL, DEFAULT_MODEL, DEFAULT_PROMPT, DEFAULT_TIMEOUT


class LLMEndpointError(RuntimeError):
    """Raised when the LLM endpoint is unreachable or returns an error."""


class LLMClient:
    """Small client that sends images to a chat/completions-style endpoint.

    The endpoint must accept OpenAI-shaped chat completion requests with
    image_url content items (data URIs). Default base URL targets a local
    Ollama instance running its OpenAI-compatible API on port 11434.
    """

    def __init__(
        self,
        base_url=DEFAULT_BASE_URL,
        model=DEFAULT_MODEL,
        prompt=DEFAULT_PROMPT,
        timeout=DEFAULT_TIMEOUT,
        http_client=None,
    ):
        self.base_url = str(base_url).rstrip("/")
        self.model = model
        self.prompt = prompt
        self.timeout = timeout
        self._owns_client = http_client is None
        self._http_client = http_client or httpx.Client(
            base_url=self.base_url, timeout=timeout
        )

    def describe_images(self, image_uris, prompt=None):
        """Send image data URIs to the endpoint and return the extracted text."""
        prompt = prompt or self.prompt
        content = [{"type": "text", "text": prompt}]
        for uri in image_uris:
            content.append({"type": "image_url", "image_url": {"url": uri}})
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": content}],
            "stream": False,
        }
        try:
            response = self._http_client.post("/chat/completions", json=payload)
        except httpx.HTTPError as exc:
            raise LLMEndpointError(
                f"could not reach LLM endpoint at {self.base_url}: {exc}"
            ) from exc
        if response.status_code >= 400:
            raise LLMEndpointError(
                f"LLM endpoint returned HTTP {response.status_code}: {response.text[:200]}"
            )
        try:
            data = response.json()
            return data["choices"][0]["message"]["content"]
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise LLMEndpointError(
                f"unexpected response from LLM endpoint: {response.text[:200]!r}"
            ) from exc

    def close(self):
        if self._owns_client:
            self._http_client.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
