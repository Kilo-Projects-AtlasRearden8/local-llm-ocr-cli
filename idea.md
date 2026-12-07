Problem: People with scanned paper documents cannot easily get the text out without paying for OCR or retyping by hand. Real example: Dylan Asdale, an RN turned AI author, has a folder of scanned patient-education handouts, signed book contracts, and royalty statements as images and PDFs; copying them by hand is slow, and cloud OCR services charge per page while uploading private paperwork.

Who: Dylan Asdale and readers/customers of Asdale Dynamics, LLC — small-business owners, authors, and healthcare workers who need to extract text from local images and PDFs privately, offline, and without per-page fees.

Today: They retype documents by hand (slow, error-prone) or pay for cloud OCR such as Adobe Acrobat OCR or AWS Textract (costs money, requires internet, sends private documents to third-party servers).

Alternatives: 1) Tesseract OCR — free and local, but accuracy drops on messy scans, handwriting, and complex layouts, with no way to ask follow-up questions about the page; 2) Cloud multimodal LLM APIs such as OpenAI GPT-4V — accurate, but cost per request, require API keys, and upload documents off the device.

Why this wins: A small Python CLI that sends local images and PDF pages to a local multimodal LLM through a configurable OpenAI-compatible endpoint (default Ollama), so documents never leave the machine, no API keys are needed, there are no per-page fees, and it works offline once models are downloaded — with a mock endpoint for offline tests.

VERDICT: BUILD
