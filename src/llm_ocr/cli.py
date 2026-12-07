"""Command-line interface for llm-ocr."""

from __future__ import annotations

import argparse
import os
import sys

from .client import LLMEndpointError, LLMClient
from .config import DEFAULT_BASE_URL, DEFAULT_MODEL, DEFAULT_PROMPT
from .extract import SUPPORTED_IMAGE_EXTENSIONS, extract_file, save_result

PROG = "llm-ocr"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=PROG,
        description=(
            "Extract text from local images and PDFs using a local multimodal LLM "
            "through a configurable OpenAI-compatible endpoint (default Ollama). "
            "Results are saved locally. No API keys required."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    extract = sub.add_parser("extract", help="extract text from an image or PDF file")
    extract.add_argument("path", help="local image or PDF file to read")
    extract.add_argument(
        "--output",
        "-o",
        default=os.environ.get("LLM_OCR_OUTPUT_DIR", "ocr_output"),
        help="directory for the saved .txt result (default: ocr_output)",
    )
    extract.add_argument(
        "--model",
        default=os.environ.get("LLM_OCR_MODEL", DEFAULT_MODEL),
        help=f"LLM model name (default: {DEFAULT_MODEL})",
    )
    extract.add_argument(
        "--base-url",
        default=os.environ.get("LLM_OCR_BASE_URL", DEFAULT_BASE_URL),
        help=f"OpenAI-compatible endpoint base URL (default: {DEFAULT_BASE_URL})",
    )
    extract.add_argument(
        "--prompt",
        default=os.environ.get("LLM_OCR_PROMPT", DEFAULT_PROMPT),
        help="custom extraction prompt",
    )
    extract.add_argument(
        "--max-pages",
        type=int,
        default=None,
        help="only process the first N pages of a PDF",
    )
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command != "extract":
        parser.print_help(sys.stderr)
        return 2

    client = LLMClient(
        base_url=args.base_url,
        model=args.model,
        prompt=args.prompt,
    )
    try:
        try:
            text = extract_file(
                args.path, client, prompt=args.prompt, max_pages=args.max_pages
            )
        except (LLMEndpointError, FileNotFoundError, ValueError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        out_path = save_result(text, args.path, args.output)
        print(text, end="")
        if not text.endswith("\n"):
            print()
        print(f"saved: {out_path}")
        return 0
    finally:
        client.close()


if __name__ == "__main__":
    raise SystemExit(main())
