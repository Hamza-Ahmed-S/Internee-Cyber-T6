"""The authorization guardrail is the most important thing to get right."""

from __future__ import annotations

import pytest

from webpentest.models import ScanConfig
from webpentest.safety import AuthorizationError, authorize, build_target, is_loopback


@pytest.mark.parametrize(
    "host,expected",
    [
        ("localhost", True),
        ("127.0.0.1", True),
        ("127.5.5.5", True),
        ("::1", True),
        ("example.com", False),
        ("staging.internee.pk", False),
        ("8.8.8.8", False),
    ],
)
def test_is_loopback(host, expected):
    assert is_loopback(host) is expected


def test_build_target_rejects_non_http():
    with pytest.raises(ValueError):
        build_target("ftp://localhost")
    with pytest.raises(ValueError):
        build_target("not-a-url")


def test_loopback_target_is_always_authorized():
    cfg = ScanConfig(target=build_target("http://localhost:3000"), modules=[])
    authorize(cfg)  # must not raise


def test_remote_target_refused_without_authorization():
    cfg = ScanConfig(target=build_target("https://staging.internee.pk"), modules=[])
    with pytest.raises(AuthorizationError):
        authorize(cfg)


def test_remote_target_refused_without_roe():
    cfg = ScanConfig(
        target=build_target("https://staging.internee.pk"),
        modules=[],
        authorized=True,
        roe_reference="",
    )
    with pytest.raises(AuthorizationError):
        authorize(cfg)


def test_remote_target_allowed_with_authorization_and_roe():
    cfg = ScanConfig(
        target=build_target("https://staging.internee.pk"),
        modules=[],
        authorized=True,
        roe_reference="docs/rules-of-engagement.md",
    )
    authorize(cfg)  # must not raise
