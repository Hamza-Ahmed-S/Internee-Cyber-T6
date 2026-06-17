"""End-to-end: orchestrate a full scan and render both report formats."""

from __future__ import annotations

import json

from webpentest.models import ScanConfig
from webpentest.modules import available_modules
from webpentest.reporting import render_json, render_markdown
from webpentest.safety import build_target
from webpentest.scanner import run_scan


def _full_scan(mock_server):
    cfg = ScanConfig(
        target=build_target(mock_server),
        modules=available_modules(),
        rate_limit_per_sec=1000.0,
    )
    return run_scan(cfg)


def test_full_scan_finds_all_core_vuln_classes(mock_server):
    result = _full_scan(mock_server)
    modules_with_findings = {f.module for f in result.findings}
    assert {"sqli", "xss", "csrf"}.issubset(modules_with_findings)
    assert result.requests_sent > 0
    assert set(result.modules_run) == set(available_modules())
    assert result.warnings == []


def test_json_report_is_valid_and_sorted(mock_server):
    result = _full_scan(mock_server)
    doc = json.loads(render_json(result))
    assert doc["target_url"] == mock_server
    assert "summary" in doc and "findings" in doc
    ranks = [f["severity"] for f in doc["findings"]]
    # Critical findings must come before lower ones (sorted desc by severity).
    assert ranks and ranks[0] == "Critical"


def test_markdown_report_contains_key_sections(mock_server):
    result = _full_scan(mock_server)
    md = render_markdown(result)
    assert "# Web Application Penetration Test — Scan Report" in md
    assert "## Summary" in md
    assert "## Findings" in md
    assert "SQL Injection" in md
    assert "Remediation" in md
