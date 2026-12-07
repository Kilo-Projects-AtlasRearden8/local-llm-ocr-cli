"""Shared fixtures: a fake OpenAI-compatible LLM endpoint for offline tests."""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest


class MockHandler(BaseHTTPRequestHandler):
    """Records POST bodies and returns a canned chat/completions response."""

    requests = []
    fail = False
    reply = "EXTRACTED TEXT"

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)
        MockHandler.requests.append((self.path, body))

        if MockHandler.fail:
            body_bytes = b"server error"
            self.send_response(500)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body_bytes)))
            self.end_headers()
            self.wfile.write(body_bytes)
            return

        payload = json.loads(body) if body else {}
        reply = payload.get("mock_reply", MockHandler.reply)
        response = {"choices": [{"message": {"content": reply}}]}
        payload_bytes = json.dumps(response).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload_bytes)))
        self.end_headers()
        self.wfile.write(payload_bytes)

    def log_message(self, format, *args):  # noqa: ARG002 - silence stdlib logging
        pass


@pytest.fixture
def mock_endpoint():
    """Yield a base URL for a throwaway local HTTP endpoint that mocks an LLM."""
    MockHandler.requests.clear()
    MockHandler.fail = False
    MockHandler.reply = "EXTRACTED TEXT"
    server = ThreadingHTTPServer(("127.0.0.1", 0), MockHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        host, port = server.server_address
        yield f"http://{host}:{port}"
    finally:
        server.shutdown()
        server.server_close()
