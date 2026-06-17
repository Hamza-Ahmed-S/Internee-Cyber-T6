"""A tiny, deliberately-vulnerable WSGI app used as a scan target in tests.

It mimics the handful of OWASP Juice Shop behaviors our modules look for, plus
matching *safe* endpoints so we can prove the modules don't cry wolf. Served
in-process on a random localhost port by the ``mock_server`` fixture — no Docker
or network access required to run the suite.

Vulnerable behaviors:
* ``GET  /rest/products/search?q='``  -> leaks an SQLite error (error-based SQLi)
* ``POST /rest/user/login``           -> tautology email bypasses auth (SQLi)
* ``GET  /search?q=<script>``         -> reflects input unencoded into HTML (XSS)
* ``GET  /profile``                   -> POST form with no anti-CSRF token
* ``GET  /``                          -> sets a session cookie without SameSite,
                                          and omits security headers

Safe behaviors (negative controls):
* ``GET  /account``  -> POST form *with* a CSRF token
* ``GET  /``         -> does not reflect the ``q`` parameter
* ``GET  /rest/products/search`` returns JSON (XSS module must ignore it)
"""

from __future__ import annotations

import json
from urllib.parse import parse_qs


def _read_json_body(environ) -> dict:
    try:
        length = int(environ.get("CONTENT_LENGTH") or 0)
    except (TypeError, ValueError):
        length = 0
    if length <= 0:
        return {}
    raw = environ["wsgi.input"].read(length)
    try:
        return json.loads(raw.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return {}


def application(environ, start_response):
    path = environ.get("PATH_INFO", "/")
    method = environ.get("REQUEST_METHOD", "GET")
    query = parse_qs(environ.get("QUERY_STRING", ""))
    q = (query.get("q", [""])[0])

    def respond(status, body, headers):
        if isinstance(body, str):
            body = body.encode("utf-8")
        start_response(status, headers)
        return [body]

    # --- error-based SQL injection -------------------------------------
    if path == "/rest/products/search":
        if "'" in q or '"' in q:
            body = "SQLITE_ERROR: unrecognized token: \"" + q + "\""
            return respond("500 Internal Server Error", body,
                           [("Content-Type", "text/plain")])
        body = json.dumps({"status": "success", "data": []})
        return respond("200 OK", body, [("Content-Type", "application/json")])

    # --- SQL injection authentication bypass ---------------------------
    if path == "/rest/user/login" and method == "POST":
        creds = _read_json_body(environ)
        email = str(creds.get("email", ""))
        if "OR 1=1" in email.upper() or "'='" in email or email.endswith("'--"):
            body = json.dumps({"authentication": {"token": "eyJFAKE.jwt.token"}})
            return respond("200 OK", body, [("Content-Type", "application/json")])
        return respond("401 Unauthorized", json.dumps({"error": "Invalid credentials"}),
                       [("Content-Type", "application/json")])

    # --- reflected XSS --------------------------------------------------
    if path == "/search":
        body = f"<html><body><h1>Results for {q}</h1></body></html>"
        return respond("200 OK", body, [("Content-Type", "text/html; charset=utf-8")])

    # --- CSRF: form without a token ------------------------------------
    if path == "/profile":
        body = (
            "<html><body><form method='POST' action='/profile/update'>"
            "<input name='email' type='text'>"
            "<input name='bio' type='text'>"
            "<button type='submit'>Save</button></form></body></html>"
        )
        return respond("200 OK", body, [("Content-Type", "text/html")])

    # --- CSRF safe control: form WITH a token --------------------------
    if path == "/account":
        body = (
            "<html><body><form method='POST' action='/account/update'>"
            "<input name='_csrf' type='hidden' value='tok-123'>"
            "<input name='email' type='text'>"
            "<button type='submit'>Save</button></form></body></html>"
        )
        return respond("200 OK", body, [("Content-Type", "text/html")])

    # --- root: session cookie without SameSite, missing security headers
    if path == "/":
        body = "<html><body><h1>Mock Shop</h1><p>Welcome</p></body></html>"
        headers = [
            ("Content-Type", "text/html"),
            ("Set-Cookie", "session=abc123; Path=/; HttpOnly"),
            # Intentionally one security header present, the rest missing.
            ("X-Content-Type-Options", "nosniff"),
        ]
        return respond("200 OK", body, headers)

    return respond("404 Not Found", "not found", [("Content-Type", "text/plain")])
