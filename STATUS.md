# STATUS

## What was built

`llm-ocr` — a local-first Python CLI (v0.1.0) that extracts text from local
images and PDFs using a local multimodal LLM via a configurable OpenAI-compatible
endpoint (default Ollama at http://localhost:11434/v1). Extracted text is saved
locally to `ocr_output/<file>.txt` and printed to the terminal. No API keys, no
per-page fees, and documents never leave the machine.

Built by Dylan Asdale for Asdale Dynamics, LLC (Indiana, formed October 2026).
MIT licensed. See LICENSE and README.md.

## Files

- idea.md — problem/victim/alternatives/verdict (STEP 0; VERDICT: BUILD)
- LICENSE — MIT, Copyright (c) 2026 Asdale Dynamics, LLC
- README.md — usage, configuration, tests, license, troubleshooting, Asdale Dynamics credit
- STATUS.md — this file
- pyproject.toml — packaging, dependencies, `llm-ocr` console script, pytest config
- src/llm_ocr/__init__.py
- src/llm_ocr/config.py — defaults and environment-variable resolution (single source of truth)
- src/llm_ocr/client.py — LLM endpoint client (chat/completions, image data URIs)
- src/llm_ocr/extract.py — image/PDF text extraction and local saving
- src/llm_ocr/cli.py — argparse CLI (`llm-ocr extract ...`)
- tests/conftest.py — mock OpenAI-compatible HTTP endpoint for offline tests
- tests/test_client.py — client payload/error handling and Config resolution tests
- tests/test_extract.py — extraction, PDF pages, fallback, save tests
- .gitignore

## How to run

```bash
# install
pip install -e .

# start a local LLM (default target), e.g. Ollama
ollama pull llava
ollama serve

# extract text from an image or PDF
llm-ocr extract receipt.png
llm-ocr extract contract.pdf --output ./extracted --model llava --max-pages 5

# environment overrides
export LLM_OCR_BASE_URL=http://localhost:11434/v1
export LLM_OCR_MODEL=llava
export LLM_OCR_OUTPUT_DIR=./extracted
llm-ocr extract page.png

# run tests (mock endpoint; no network, no API keys)
pytest
```

## Verification results

- `pytest`: 12 passed (tests run against a mock local HTTP endpoint; no network, no API keys).
- `pip install -e .`: succeeds; `llm-ocr --help` and `llm-ocr extract` work.
- CLI smoke test against a mock endpoint: RC 0, extracted text printed and saved to `ocr_output/<file>.txt`; environment variable overrides (`LLM_OCR_BASE_URL`, `LLM_OCR_MODEL`, `LLM_OCR_OUTPUT_DIR`) verified working.
- No stubs, TODOs, placeholder content, secrets, or API keys in any file.
- No `.github/workflows` directory; no remote repository referenced or created; nothing pushed or published.

## Known gaps

- PDF pages are processed via `pypdf` embedded images plus the native text layer.
  There is no PDF rasterizer (e.g. pymupdf/poppler) in the dependency set, so a
  purely vector-drawn page with no embedded image and no text layer yields
  `[no image content]`. Scanned image-based PDFs work because each page's image
  is sent to the LLM.
- Requires a running multimodal LLM at the endpoint; Ollama is the default but
  any OpenAI-compatible server can be configured with `--base-url`/`--model`.
- Default prompt is English-oriented; accuracy depends on the model used.
