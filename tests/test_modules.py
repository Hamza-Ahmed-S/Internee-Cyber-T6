"""Each detection module must flag the vulnerable endpoint and stay quiet on the
safe one. These run against the in-process mock target."""

from __future__ import annotations

from webpentest.models import Severity
from webpentest.modules.csrf import CsrfModule
from webpentest.modules.headers import HeadersModule
from webpentest.modules.sqli import SqlInjectionModule
from webpentest.modules.xss import XssModule


def test_sqli_detects_error_based_and_auth_bypass(client, target):
    findings = SqlInjectionModule().run(client, target)
    names = {f.name for f in findings}
    assert "Error-based SQL Injection" in names
    assert "SQL Injection authentication bypass" in names
    assert all(f.severity is Severity.CRITICAL for f in findings)
    assert all(f.cwe == "CWE-89" for f in findings)


def test_xss_detects_reflected_on_search_only(client, target):
    findings = XssModule().run(client, target)
    assert len(findings) >= 1
    endpoints = {f.endpoint for f in findings}
    # The reflection happens on /search, not on / (which doesn't echo input)
    # nor on the JSON product-search endpoint.
    assert any("/search" in e for e in endpoints)
    assert not any(e.startswith("GET /?") for e in endpoints)
    for f in findings:
        assert f.severity is Severity.HIGH
        assert f.cwe == "CWE-79"


def test_csrf_flags_tokenless_form_not_protected_form(client, target):
    findings = CsrfModule().run(client, target)
    endpoints = [f.endpoint for f in findings]
    # /profile form has no token -> flagged
    assert any("/profile/update" in e for e in endpoints)
    # /account form has a token -> must NOT be flagged
    assert not any("/account/update" in e for e in endpoints)


def test_csrf_flags_cookie_without_samesite(client, target):
    findings = CsrfModule().run(client, target)
    names = {f.name for f in findings}
    assert "Session cookie without SameSite attribute" in names


def test_headers_reports_missing_but_not_present_header(client, target):
    findings = HeadersModule().run(client, target)
    missing = {f.name for f in findings}
    # CSP is missing on the mock root -> reported
    assert "Missing security header: Content-Security-Policy" in missing
    # X-Content-Type-Options IS set on the mock root -> not reported
    assert "Missing security header: X-Content-Type-Options" not in missing
