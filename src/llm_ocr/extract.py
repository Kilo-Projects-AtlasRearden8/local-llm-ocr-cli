"""Extraction logic: turn local images and PDF pages into text via the LLM client."""

from __future__ import annotations

import base64
from io import BytesIO
from pathlib import Path

from PIL import Image
from pypdf import PdfReader

from .client import LLMClient

SUPPORTED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff", ".gif"}


def image_file_to_data_uri(path) -> str:
    """Encode a local image file as a PNG data URI."""
    with Image.open(path) as img:
        img = img.convert("RGB")
        buf = BytesIO()
        img.save(buf, format="PNG")
        return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def image_bytes_to_data_uri(data: bytes) -> str:
    """Encode raw image bytes as a data URI, preserving PNG/JPEG when possible."""
    with Image.open(BytesIO(data)) as img:
        fmt = (img.format or "PNG").upper()
        mime = "jpeg" if fmt == "JPEG" else "png"
        save_fmt = "JPEG" if fmt == "JPEG" else "PNG"
        img = img.convert("RGB")
        buf = BytesIO()
        img.save(buf, format=save_fmt)
        return f"data:image/{mime};base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def _iter_pdf_pages(path):
    reader = PdfReader(str(path))
    for index, page in enumerate(reader.pages):
        yield index + 1, page


def extract_text_from_pdf(path, client: LLMClient, prompt=None, max_pages=None):
    """Extract text from every page of a PDF.

    Pages with embedded images are sent to the multimodal LLM. Pages with only a
    text layer fall back to pypdf's native text extraction so nothing is lost.
    """
    parts = []
    for number, page in _iter_pdf_pages(path):
        if max_pages is not None and number > max_pages:
            break
        pictures = page.images
        if pictures:
            uris = [image_bytes_to_data_uri(pic.data) for pic in pictures]
            text = client.describe_images(uris, prompt)
            parts.append(f"=== Page {number} ===\n{(text or '').strip()}")
        else:
            native = page.extract_text() or ""
            if native.strip():
                parts.append(f"=== Page {number} (text layer) ===\n{native.strip()}")
            else:
                parts.append(f"=== Page {number} ===\n[no image content]")
    return "\n\n".join(parts)


def extract_file(path, client: LLMClient, prompt=None, max_pages=None):
    """Extract text from one local image or PDF file."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"file not found: {path}")
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return extract_text_from_pdf(path, client, prompt, max_pages)
    if suffix in SUPPORTED_IMAGE_EXTENSIONS:
        return client.describe_images([image_file_to_data_uri(path)], prompt)
    raise ValueError(
        f"unsupported file type '{suffix}' for {path.name} "
        f"(supported: {', '.join(sorted(SUPPORTED_IMAGE_EXTENSIONS | {'.pdf'}))})"
    )


def save_result(text: str, source_path, output_dir: str) -> Path:
    """Save extracted text to <output_dir>/<source-stem>.txt and return its path."""
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{Path(source_path).stem}.txt"
    out_path.write_text(text, encoding="utf-8")
    return out_path
