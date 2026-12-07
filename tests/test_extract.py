"""Tests for extraction logic against a mock endpoint."""

from __future__ import annotations

import base64
import json
from io import BytesIO

from conftest import MockHandler
from PIL import Image, ImageDraw
from pypdf import PdfWriter

from llm_ocr.client import LLMClient

from llm_ocr.client import LLMClient
from llm_ocr.extract import (
    SUPPORTED_IMAGE_EXTENSIONS,
    extract_file,
    image_bytes_to_data_uri,
    image_file_to_data_uri,
    save_result,
)


def _make_png(path, text):
    image = Image.new("RGB", (300, 100), "white")
    ImageDraw.Draw(image).text((10, 10), text, fill="black")
    image.save(path, "PNG")


def test_image_extraction_sends_data_uri(tmp_path, mock_endpoint):
    png = tmp_path / "note.png"
    _make_png(png, "HELLO WORLD")

    client = LLMClient(base_url=mock_endpoint, model="llava", timeout=10)
    try:
        result = extract_file(png, client, prompt="Transcribe:")
    finally:
        client.close()

    assert result == "EXTRACTED TEXT"

    _, body = MockHandler.requests[-1]
    payload = json.loads(body)
    image_item = payload["messages"][0]["content"][1]
    uri = image_item["image_url"]["url"]
    assert uri.startswith("data:image/png;base64,")
    # round-trip: decodable image
    payload_bytes = base64.b64decode(uri.split(",", 1)[1])
    with Image.open(BytesIO(payload_bytes)) as round_tripped:
        assert round_tripped.mode == "RGB"


def test_pdf_pages_sent_to_endpoint(tmp_path, mock_endpoint):
    pdf = tmp_path / "doc.pdf"
    pages = [Image.new("RGB", (200, 100), "white") for _ in range(2)]
    ImageDraw.Draw(pages[0]).text((10, 10), "PAGE ONE", fill="black")
    ImageDraw.Draw(pages[1]).text((10, 10), "PAGE TWO", fill="black")
    pages[0].save(pdf, save_all=True, append_images=pages[1:])

    client = LLMClient(base_url=mock_endpoint, timeout=10)
    try:
        result = extract_file(pdf, client)
    finally:
        client.close()

    assert result.count("EXTRACTED TEXT") == 2
    assert "=== Page 1 ===" in result
    assert "=== Page 2 ===" in result

    bodies = [json.loads(b) for _, b in MockHandler.requests]
    assert len(bodies) == 2
    for body in bodies:
        assert body["model"] == "llava"
        images = [
            item for item in body["messages"][0]["content"] if item["type"] == "image_url"
        ]
        assert len(images) == 1


def test_pdf_text_layer_fallback(tmp_path, mock_endpoint):
    """PDF page with no embedded image uses pypdf's native text layer."""
    from pypdf import PdfWriter

    pdf = tmp_path / "empty.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)
    with open(pdf, "wb") as fh:
        writer.write(fh)

    client = LLMClient(base_url=mock_endpoint, timeout=10)
    try:
        result = extract_file(pdf, client)
    finally:
        client.close()

    assert "[no image content]" in result
    assert "=== Page 1 ===" in result


def test_unsupported_file_type(tmp_path):
    bad = tmp_path / "notes.txt"
    bad.write_text("just text", encoding="utf-8")
    client = LLMClient(base_url="http://localhost:11434/v1", timeout=10)
    try:
        try:
            extract_file(bad, client)
        except ValueError as exc:
            assert "unsupported file type" in str(exc)
        else:
            raise AssertionError("expected ValueError")
    finally:
        client.close()


def test_save_result_creates_output_file(tmp_path, mock_endpoint):
    png = tmp_path / "note.png"
    _make_png(png, "TEXT")

    client = LLMClient(base_url=mock_endpoint, timeout=10)
    try:
        result = extract_file(png, client)
    finally:
        client.close()

    out_dir = tmp_path / "out"
    out_path = save_result(result, png, out_dir)
    assert out_path == out_dir / "note.txt"
    assert out_path.read_text(encoding="utf-8") == result


def test_image_bytes_to_data_uri_detects_format():
    image = Image.new("RGB", (10, 10), "white")
    from io import BytesIO

    buf = BytesIO()
    image.save(buf, format="PNG")
    uri = image_bytes_to_data_uri(buf.getvalue())
    assert uri.startswith("data:image/png;base64,")

    buf = BytesIO()
    image.save(buf, format="JPEG", quality=90)
    uri = image_bytes_to_data_uri(buf.getvalue())
    assert uri.startswith("data:image/jpeg;base64,")
