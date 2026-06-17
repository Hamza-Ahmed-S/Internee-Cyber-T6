"""Shared pytest fixtures: an in-process mock target server and an HTTP client."""

from __future__ import annotations

import threading
from wsgiref.simple_server import WSGIRequestHandler, WSGIServer, make_server

import pytest

from webpentest.http_client import HttpClient
from webpentest.safety import build_target

from .mock_target import application


@pytest.fixture(scope="session")
def mock_server():
    """Start the vulnerable mock app on a random localhost port for the session."""

    class _QuietHandler(WSGIRequestHandler):
        def log_message(self, *args, **kwargs):  # silence per-request logging
            pass

    server: WSGIServer = make_server(
        "127.0.0.1", 0, application, handler_class=_QuietHandler
    )
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address
    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        server.shutdown()
        thread.join(timeout=5)


@pytest.fixture
def target(mock_server):
    return build_target(mock_server)


@pytest.fixture
def client():
    # High rate limit so the suite runs fast; loopback only.
    c = HttpClient(timeout=5.0, rate_limit_per_sec=1000.0)
    try:
        yield c
    finally:
        c.close()
