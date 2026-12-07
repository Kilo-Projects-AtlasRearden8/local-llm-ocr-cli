"""Command-line interface for llm-ocr."""

from __future__ import annotations

import argparse
import sys

from .client import LLMEndpointError, LLMClient
from .config import (
    DEFAULT_BASE_URL,
    DEFAULT_MODEL,
    DEFAULT_PROMPT,
    DEFAULT_TIMEOUT,
    DEFAULT_OUTPUT_DIR,
    Config,
)
from .extract import extract_file, save_result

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
        default=None,
        help=f"directory for the saved .txt result (default: {DEFAULT_OUTPUT_DIR}, or LLM_OCR_OUTPUT_DIR)",
    )
    extract.add_argument(
        "--model",
        default=None,
        help=f"LLM model name (default: {DEFAULT_MODEL}, or LLM_OCR_MODEL)",
    )
    extract.add_argument(
        "--base-url",
        default=None,
        help=f"OpenAI-compatible endpoint base URL (default: {DEFAULT_BASE_URL}, or LLM_OCR_BASE_URL)",
    )
    extract.add_argument(
        "--prompt",
        default=None,
        help="custom extraction prompt (default: built-in, or LLM_OCR_PROMPT)",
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

    # Config resolves defaults from environment variables; CLI args override them.
    config = Config(
        base_url=args.base_url,
        model=args.model,
        prompt=args.prompt,
        output_dir=args.output,
    )

    client = LLMClient(
        base_url=config.base_url,
        model=config.model,
        prompt=config.prompt,
        timeout=DEFAULT_TIMEOUT,
    )
    try:
        try:
            text = extract_file(
                args.path, client, prompt=config.prompt, max_pages=args.max_pages
            )
        except (LLMEndpointError, FileNotFoundError, ValueError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        out_path = save_result(text, args.path, config.output_dir)
        print(text, end="")
        if not text.endswith("\n"):
            print()
        print(f"saved: {out_path}")
        return 0
    finally:
        client.close()


if __name__ == "__main__":
    raise SystemExit(main())
