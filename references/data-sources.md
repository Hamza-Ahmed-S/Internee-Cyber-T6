# References & Data Sources

The standards, tools, and practice targets this engagement is built on.

## Practice target

- **OWASP Juice Shop** — the deliberately vulnerable web app used as the legal
  testing target. <https://owasp.org/www-project-juice-shop/> ·
  <https://github.com/juice-shop/juice-shop>
  - Run locally: `docker run --rm -p 3000:3000 bkimminich/juice-shop`

## Standards & frameworks

- **OWASP Top 10 (2021)** — the reference taxonomy for findings.
  <https://owasp.org/Top10/>
  - A01 Broken Access Control · A03 Injection · A05 Security Misconfiguration ·
    A07 Identification & Authentication Failures
- **OWASP Web Security Testing Guide (WSTG)** — the testing methodology.
  <https://owasp.org/www-project-web-security-testing-guide/>
- **OWASP ASVS** — verification requirements for building secure apps.
  <https://owasp.org/www-project-application-security-verification-standard/>
- **PTES** — Penetration Testing Execution Standard (engagement phases).
  <http://www.pentest-standard.org/>
- **CWE** — Common Weakness Enumeration. CWE-89 (SQLi), CWE-79 (XSS),
  CWE-352 (CSRF), CWE-693 (protection mechanism failure).
  <https://cwe.mitre.org/>
- **CVSS v3.1** — severity scoring. <https://www.first.org/cvss/v3-1/specification-document>

## Vulnerability-specific cheat sheets (OWASP)

- SQL Injection Prevention — <https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html>
- Cross-Site Scripting Prevention — <https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html>
- Cross-Site Request Forgery Prevention — <https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html>
- HTTP Security Response Headers — <https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html>

## Tools

- **OWASP ZAP** — open-source DAST scanner & proxy. <https://www.zaproxy.org/>
  (see [owasp-zap-guide.md](../docs/owasp-zap-guide.md))
- **Burp Suite** (Community/Pro) — interception proxy. <https://portswigger.net/burp>
  (see [burp-suite-guide.md](../docs/burp-suite-guide.md))
- **PortSwigger Web Security Academy** — free labs for SQLi/XSS/CSRF practice.
  <https://portswigger.net/web-security>

## This toolkit

- `webpentest` — the custom Python scanner in [`src/webpentest/`](../src/webpentest/),
  built for Task 6. Detection logic for each class lives in
  [`src/webpentest/modules/`](../src/webpentest/modules/).
