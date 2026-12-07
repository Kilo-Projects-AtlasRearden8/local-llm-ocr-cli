# llm-ocr

Local-first CLI that extracts text from local images and PDFs using a local
multimodal LLM through a configurable OpenAI-compatible endpoint (default
Ollama). Extracted text is saved locally as `.txt` files. No API keys, no
per-page fees, and no documents leave your machine.

Built and maintained by **Asdale Dynamics, LLC** (Indiana, formed October
2026) — beginner-friendly AI education, books, and practical local-first
tools. Part of the same plain-English, step-by-step spirit as *The Massive AI
Manual* and dylanasdale.github.io.

## What it does

- Reads local images (PNG, JPG, JPEG, WEBP, BMP, TIFF, GIF) and PDFs.
- Sends each page/image to a multimodal LLM at an OpenAI-compatible endpoint.
- Writes the extracted text to `ocr_output/<file>.txt` (configurable) and
  prints it to the terminal.
- Works offline once your LLM model is downloaded; ideal for paperwork,
  scanned contracts, receipts, and handwritten notes you do not want to upload
  to a cloud OCR service.

## Usage

### 1. Install

```bash
git clone https://github.com/Asdale-Dynamics/llm-ocr.git   # or copy this folder
cd llm-ocr
pip install -e .
```

(Requires Python 3.9+. Installs `httpx`, `Pillow`, and `pypdf`.)

### 2. Start your local LLM

The default endpoint is a local Ollama instance at
`http://localhost:11434/v1`. Pull a vision model first:

```bash
ollama pull llava
ollama serve
```

Any OpenAI-compatible server works (Ollama, LM Studio, etc.).

### 3. Extract text from an image

```bash
llm-ocr extract receipt.png
```

Output:

```text
SALE RECEIPT
...
saved: ocr_output/receipt.txt
```

### 4. Extract text from a PDF

```bash
llm-ocr extract scanned_contract.pdf --output ./extracted
```

Pages with embedded images go to the LLM; pages with only a text layer use the
PDF's native text layer.

### 5. Use a different model or endpoint

```bash
llm-ocr extract form.jpg --model qwen2.5-vl:7b
llm-ocr extract invoice.png --base-url http://localhost:1234/v1 --model mistral-vision
```

Equivalent environment variables:

```bash
export LLM_OCR_BASE_URL=http://localhost:11434/v1
export LLM_OCR_MODEL=llava
export LLM_OCR_PROMPT="Transcribe this document. Keep line breaks."
export LLM_OCR_OUTPUT_DIR=./extracted
llm-ocr extract page.png
```

### 6. Only the first N pages of a PDF

```bash
llm-ocr extract long.pdf --max-pages 3
```

## How it works

Images are converted to PNG data URIs and sent in a single chat/completions
request with `stream: false`. PDF pages are inspected with `pypdf`: pages with
embedded images are sent to the LLM one page at a time; text-only pages fall
back to the embedded text layer. Results are written to
`<output-dir>/<source-stem>.txt`.

## Tests

```bash
pytest
```

Tests run against a mock local HTTP endpoint — no network, no API keys.

## License

MIT. Copyright (c) 2026 Asdale Dynamics, LLC. See `LICENSE`.

## Credit

Created by Dylan Asdale for **Asdale Dynamics, LLC** — Indiana, formed
October 2026. Beginner-friendly AI education, books and guides, and practical
open-source tools. More plain-English AI guides at dylanasdale.github.io.
