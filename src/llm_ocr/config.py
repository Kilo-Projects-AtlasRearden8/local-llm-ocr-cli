"""Configuration for the llm-ocr CLI."""

import os

DEFAULT_BASE_URL = "http://localhost:11434/v1"
DEFAULT_MODEL = "llava"
DEFAULT_PROMPT = (
    "Extract all readable text from this image. Return only the extracted text, "
    "preserving reading order and line breaks. If the image contains no readable "
    "text, reply with exactly: [no text]"
)
DEFAULT_TIMEOUT = 120.0
DEFAULT_OUTPUT_DIR = "ocr_output"


class Config:
    """Runtime configuration, resolved from arguments with environment fallbacks."""

    def __init__(
        self,
        base_url=None,
        model=None,
        prompt=None,
        timeout=DEFAULT_TIMEOUT,
        output_dir=None,
    ):
        self.base_url = base_url or os.environ.get("LLM_OCR_BASE_URL") or DEFAULT_BASE_URL
        self.model = model or os.environ.get("LLM_OCR_MODEL") or DEFAULT_MODEL
        self.prompt = prompt or os.environ.get("LLM_OCR_PROMPT") or DEFAULT_PROMPT
        self.timeout = timeout
        self.output_dir = output_dir or os.environ.get("LLM_OCR_OUTPUT_DIR") or DEFAULT_OUTPUT_DIR

    @property
    def endpoint(self) -> str:
        return str(self.base_url).rstrip("/")
