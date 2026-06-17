# Internee.pk — Web Application Penetration Testing Toolkit (Task 6)

A complete, runnable penetration-testing project for **Internee.pk**. It pairs a
purpose-built Python scanner — `webpentest` — that detects **SQL Injection,
Cross-Site Scripting (XSS), and Cross-Site Request Forgery (CSRF)** with a full,
professional **penetration-test report** and **OWASP ZAP / Burp Suite**
methodology guides.

All active testing in this repository targets **OWASP Juice Shop**, the
OWASP-endorsed deliberately-vulnerable web application, running locally. The
same toolkit and process apply to the real Internee.pk staging site **only with
a signed [Rules of Engagement](docs/rules-of-engagement.md)** — the scanner
*refuses by design* to attack any non-local host without explicit authorization.

> ⚖️ **Ethics & authorization.** Active security testing of systems you do not
> own or have written permission to test is illegal. This project enforces that:
> non-loopback targets are blocked unless you pass `--i-have-authorization` **and**
> reference a signed RoE. Use it only against your local Juice Shop or an
> authorized scope.

---

## Objectives → where they live

| # | Task objective | Where it's delivered |
|---|----------------|----------------------|
| 1 | Penetration-test critical areas (login, profiles, APIs) | [`docs/penetration-test-report.md`](docs/penetration-test-report.md) |
| 2 | Detect **SQL Injection, XSS, CSRF** | [`src/webpentest/modules/`](src/webpentest/modules/) (runnable scanner) |
| 3 | Use **OWASP ZAP / Burp Suite** for automated scanning | [`docs/owasp-zap-guide.md`](docs/owasp-zap-guide.md), [`docs/burp-suite-guide.md`](docs/burp-suite-guide.md) |
| 4 | Test on a permitted target (**OWASP Juice Shop**) | [`config/targets/juice-shop.yaml`](config/targets/juice-shop.yaml) |
| 5 | Ensure **data protection** | [`docs/data-protection-recommendations.md`](docs/data-protection-recommendations.md) |

---

## Quick start

```bash
# 1. Install
python -m pip install -r requirements.txt
python -m pip install -e .        # exposes the `webpentest` command

# 2. Start the practice target (OWASP Juice Shop)
docker run --rm -p 3000:3000 bkimminich/juice-shop
#   ...or:  npm install -g juice-shop && juice-shop

# 3. Scan it and write reports
webpentest scan --target http://localhost:3000 --out out/juice-shop

#    Reports: out/juice-shop.json (machine-readable) + out/juice-shop.md (report)
```

List the detection modules:

```bash
webpentest list-modules
#   sqli     SQL Injection
#   xss      Cross-Site Scripting (Reflected)
#   csrf     Cross-Site Request Forgery
#   headers  Security Headers
```

Run only specific modules, or use it as a CI gate:

```bash
webpentest scan --modules sqli,xss --target http://localhost:3000
webpentest scan --target http://localhost:3000 --fail-on high   # exit 1 if a High+ is found
```

A real worked example of the output is committed at
[`docs/examples/sample-scan.md`](docs/examples/sample-scan.md).

---

## What it detects

| Module | Vulnerability | Technique | OWASP / CWE |
|--------|---------------|-----------|-------------|
| `sqli` | SQL Injection | Error-based + authentication bypass (`' OR 1=1--`) | A03 / CWE-89 |
| `xss` | Reflected XSS | Marker-tagged payloads reflected unencoded in HTML | A03 / CWE-79 |
| `csrf` | CSRF | Missing anti-CSRF token on POST forms + missing `SameSite` | A01 / CWE-352 |
| `headers` | Security misconfig | Missing CSP / HSTS / X-Frame-Options / nosniff | A05 / CWE-693 |

Detection logic is deliberately **conservative and high-confidence** — it favors
strong evidence over volume, which is what you want when testing a system you
must not disrupt. See [`docs/methodology.md`](docs/methodology.md) for the full
approach and its limitations.

---

## Repository map

```
Task 6/
├── README.md                         ← you are here
├── pyproject.toml / requirements.txt ← packaging & deps (requests, PyYAML; pytest)
├── src/webpentest/                   ← the scanner package
│   ├── cli.py                        CLI entry point (`webpentest`)
│   ├── safety.py                     authorization guardrail (loopback-only by default)
│   ├── http_client.py                polite, rate-limited HTTP wrapper
│   ├── scanner.py                    orchestrator: runs modules, aggregates findings
│   ├── models.py                     Finding / Severity / ScanResult data models
│   ├── modules/                      detection modules
│   │   ├── sqli.py  xss.py  csrf.py  headers.py
│   └── reporting/                    json_report.py + markdown_report.py
├── config/
│   ├── payloads/                     sqli.txt, xss.txt, sql-error-signatures.txt
│   └── targets/juice-shop.yaml       target profile for OWASP Juice Shop
├── tests/                            pytest suite (in-process mock vulnerable app)
├── docs/
│   ├── penetration-test-report.md    FLAGSHIP report (findings, CVSS, remediation)
│   ├── methodology.md                OWASP WSTG-aligned testing methodology
│   ├── owasp-zap-guide.md            automated + manual ZAP walkthrough
│   ├── burp-suite-guide.md           manual Burp walkthrough
│   ├── rules-of-engagement.md        authorization template for the real site
│   ├── vulnerability-classes.md      SQLi / XSS / CSRF explained + prevention
│   ├── data-protection-recommendations.md
│   └── examples/sample-scan.{md,json}  real generated tool output
└── references/data-sources.md        OWASP, CWE, CVSS, tooling references
```

---

## Development

```bash
python -m pip install -e ".[dev]"
python -m pytest            # 24 tests
```

The test suite spins up a small in-process **mock vulnerable web app**
([`tests/mock_target.py`](tests/mock_target.py)) on a random localhost port and
asserts each module flags the vulnerable endpoint while staying quiet on the safe
control — so the whole suite runs offline, no Docker or live target required.

---

## Document control

| Field | Value |
|-------|-------|
| Project | Internee.pk Security Internship — Task 6 |
| Component | `webpentest` toolkit + penetration-test report |
| Version | 1.0.0 |
| Date | 2026-06-13 |
| Practice target | OWASP Juice Shop (local) |
| Classification | Internal — Confidential |

> ⚠️ Use only against OWASP Juice Shop or a target covered by a signed Rules of
> Engagement. The authors are not responsible for unauthorized use.
