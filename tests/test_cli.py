"""CLI smoke tests: argument handling, output files, and the safety refusal."""

from __future__ import annotations

import json

from webpentest.cli import main


def test_list_modules(capsys):
    rc = main(["list-modules"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "sqli" in out and "xss" in out and "csrf" in out


def test_scan_writes_reports(mock_server, tmp_path, capsys):
    base = tmp_path / "scan"
    rc = main(
        ["scan", "--target", mock_server, "--out", str(base),
         "--rate-limit", "1000", "--fail-on", "critical"]
    )
    # Critical SQLi present in the mock -> non-zero exit by the fail-on gate.
    assert rc == 1
    assert (tmp_path / "scan.json").exists()
    assert (tmp_path / "scan.md").exists()
    doc = json.loads((tmp_path / "scan.json").read_text(encoding="utf-8"))
    assert doc["findings"]


def test_scan_refuses_unauthorized_remote(capsys):
    rc = main(["scan", "--target", "https://example.com"])
    err = capsys.readouterr().err
    assert rc == 3
    assert "AUTHORIZATION REFUSED" in err


def test_scan_unknown_module_errors(mock_server, capsys):
    try:
        main(["scan", "--target", mock_server, "--modules", "bogus"])
    except SystemExit as exc:
        assert exc.code != 0
        return
    raise AssertionError("expected SystemExit for unknown module")
