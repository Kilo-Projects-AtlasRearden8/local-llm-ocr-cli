# llm-ocr

A small, local-first command-line tool that pulls the text out of your local
images and PDFs using a local multimodal LLM — and saves the results to plain
`.txt` files on your own computer.

No API keys. No per-page fees. No uploading your documents to a cloud OCR
service. Your paperwork stays on your machine.

Built by **Dylan Asdale** for **Asdale Dynamics, LLC** (Indiana, formed
October 2026) — plain-English AI tools for beginners, alongside *The Massive AI
Manual* and dylanasdale.github.io.

## Who this is for

Anyone who has a stack of scanned paper and doesn't want to retype it by hand
or pay a cloud service per page:

- Small-business owners digitizing receipts, invoices, and contracts
- Authors and publishers prepping scanned manuscripts for KDP or ebooks
- Healthcare workers organizing patient-education handouts (education only —
  this is not medical advice)
- Anyone who values privacy and wants their documents to stay local

## What it does

- Reads local images: PNG, JPG, JPEG, WEBP, BMP, TIFF, GIF
- Reads local PDFs: sends each page's embedded image to the LLM, and falls back
  to the PDF's built-in text layer when a page has no image
- Writes the extracted text to `ocr_output/<file>.txt` (you can change the
  folder) and prints it to the terminal
- Lets you point it at any OpenAI-compatible endpoint — Ollama by default, or
  LM Studio, or another local server

## What you need

- Python 3.9 or newer
- A local multimodal LLM server with an OpenAI-compatible API. Ollama is the
  default (`http://localhost:11434/v1`), but any compatible server works.
- A vision-capable model pulled on that server (for example `llava` on Ollama)

## Usage — step by step

### 1. Install the tool

Copy this folder onto your computer, then open a terminal inside it:

```bash
cd llm-ocr
pip install -e .
```

That installs `llm-ocr` along with its dependencies (`httpx`, `Pillow`, `pypdf`).
You should now be able to run:

```bash
llm-ocr --help
```

### 2. Start your local LLM

If you use Ollama, pull a vision model and start the server:

```bash
ollama pull llava
ollama serve
```

Ollama then exposes an OpenAI-compatible endpoint at
`http://localhost:11434/v1`, which is what `llm-ocr` uses by default.

If you use a different server (LM Studio, etc.), note its address — you'll
tell `llm-ocr` about it with `--base-url` or the `LLM_OCR_BASE_URL` variable.

### 3. Extract text from an image

```bash
llm-ocr extract receipt.png
```

You'll see the extracted text printed to the terminal, and a saved copy:

```text
saved: ocr_output/receipt.txt
```

Open `ocr_output/receipt.txt` to read the full result.

### 4. Extract text from a PDF

```bash
llm-ocr extract scanned_contract.pdf
```

Each page gets its own `=== Page N ===` section in the output file. Pages with
embedded images go to the LLM; pages that only have a text layer use the PDF's
built-in text.

To only handle the first few pages of a long PDF:

```bash
llm-ocr extract long.pdf --max-pages 3
```

### 5. Save results somewhere else

By default results go to `ocr_output/`. Change it with `--output`:

```bash
llm-ocr extract invoice.png --output ./extracted
```

### 6. Use a different model or endpoint

```bash
llm-ocr extract form.jpg --model qwen2.5-vl:7b
llm-ocr extract form.jpg --base-url http://localhost:1234/v1 --model mistral-vision
```

You can also set these once with environment variables instead of typing them
every time:

```bash
export LLM_OCR_BASE_URL=http://localhost:11434/v1
export LLM_OCR_MODEL=llava
export LLM_OCR_OUTPUT_DIR=./extracted
llm-ocr extract page.png
```

## Privacy and how it works

Your images and PDFs never leave your computer. Each image is converted to a
data URL and sent in a single request to your local LLM endpoint
(`stream: false`). There are no API keys anywhere in this project, and nothing
is telemetry'd or uploaded.

PDF handling: `llm-ocr` inspects each page with `pypdf`. Pages that contain an
embedded image are sent to the multimodal LLM one page at a time. Pages that
only have a text layer use the PDF's native text extraction, so you don't lose
anything. A page with neither an image nor a text layer is reported as having
no image content.

## Run the tests

Tests run against a mock local HTTP endpoint — no network, no API keys:

```bash
pytest
```

## License

MIT. Copyright (c) 2026 Asdale Dynamics, LLC. See `LICENSE`.

## Credit

Created by Dylan Asdale for **Asdale Dynamics, LLC** — Indiana, formed October
2026. Beginner-friendly AI education, books and guides, and practical
open-source tools you can use or share. More plain-English AI guides at
dylanasdale.github.io.

## Troubleshooting

| Problem | What to try |
|---------|-------------|
| `command not found: llm-ocr` | Run `pip install -e .` inside this folder, then try again |
| Could not reach LLM endpoint | Make sure Ollama (or your server) is running and reachable at the `--base-url` address |
| Blank or missing text | Confirm you pulled a vision-capable model (e.g. `ollama pull llava`) |
| PDF page shows `[no image content]` | That page has neither an embedded image nor a text layer; `llm-ocr` cannot read image-only vector pages without a rasterizer |
