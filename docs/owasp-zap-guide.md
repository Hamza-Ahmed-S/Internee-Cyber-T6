# OWASP ZAP — Automated & Manual Scanning Guide

[OWASP ZAP](https://www.zaproxy.org/) (Zed Attack Proxy) is a free, open-source
web application security scanner. This guide walks through using ZAP to test the
same target as the `webpentest` toolkit, so the two corroborate each other. The
toolkit gives you fast, scriptable, high-confidence findings; ZAP gives you
broad automated coverage plus an interactive proxy for manual testing.

> All steps below target a **local OWASP Juice Shop** (`http://localhost:3000`).
> Do not point ZAP's active scanner at a system you are not authorized to test —
> the active scanner sends real attack payloads.

## 0. Prerequisites

```bash
# Start the target
docker run --rm -p 3000:3000 bkimminich/juice-shop

# Install ZAP (one of):
#  - Download from https://www.zaproxy.org/download/
#  - docker run -u zap -p 8080:8080 -i ghcr.io/zaproxy/zaproxy zap-webswing.sh
```

## 1. Automated scan (the quick path)

### Option A — Automated Scan from the desktop UI
1. Open ZAP → **Quick Start** → **Automated Scan**.
2. Enter the URL to attack: `http://localhost:3000`.
3. Choose **traditional spider** + **AJAX spider** (Juice Shop is a single-page
   Angular app, so the AJAX spider is important to discover routes).
4. Click **Attack**. ZAP spiders the app, then runs the **active scanner**
   (injects SQLi/XSS/etc. payloads).
5. Review **Alerts** (bottom panel), grouped by risk.

### Option B — Headless baseline/full scan (CI-friendly)
```bash
# Passive baseline scan (safe, no attack payloads)
docker run --rm -t ghcr.io/zaproxy/zaproxy zap-baseline.py \
  -t http://host.docker.internal:3000 -r zap-baseline.html

# Full active scan (sends attack payloads — authorized targets only)
docker run --rm -t ghcr.io/zaproxy/zaproxy zap-full-scan.py \
  -t http://host.docker.internal:3000 -r zap-full.html
```
The HTML report is written to the mounted directory; map a volume with
`-v $(pwd):/zap/wrk/` to collect it.

## 2. Manual / guided testing

The proxy is where real verification happens.

1. **Configure your browser** to proxy through ZAP (default `127.0.0.1:8080`)
   and import ZAP's root CA certificate so HTTPS is intercepted.
2. **Browse the app** normally — log in, search, edit the profile. ZAP records
   every request in the **History** tab (passive scanning runs automatically).
3. **Spider** the recorded site (right-click the site → *Attack → Spider*) and
   run the **AJAX Spider** for client-side routes.
4. **Active-scan a single request:** right-click a request (e.g. the login POST
   or `/rest/products/search`) → *Attack → Active Scan*. This is more surgical
   than scanning the whole site.

## 3. Targeted testing of our three vulnerability classes

| Class | ZAP feature | How |
|-------|-------------|-----|
| **SQL Injection** | Active Scanner + **Fuzzer** | Right-click the `q` param or login body → *Fuzz*. Load payloads from [`config/payloads/sqli.txt`](../config/payloads/sqli.txt). Watch for DB error strings / response-size or timing changes. |
| **XSS (reflected)** | Active Scanner + Fuzzer | Fuzz a reflected parameter with [`config/payloads/xss.txt`](../config/payloads/xss.txt); confirm the payload returns unencoded. |
| **CSRF** | **Alerts** ("Absence of Anti-CSRF Tokens") + manual | ZAP flags forms lacking tokens; verify by replaying a state-changing request from another origin. Check `SameSite` on session cookies in the Response. |

### Fuzzing walkthrough (SQLi on login)
1. In **History**, find `POST /rest/user/login`.
2. Right-click → **Fuzz…**.
3. Highlight the `email` value in the request body → **Add** a fuzz location.
4. **Payloads → Add → File** → select `config/payloads/sqli.txt`.
5. **Start Fuzzer.** Sort results by **Status code / Size**: a `200` with a token
   among otherwise-`401` responses is your authentication-bypass hit.

## 4. Interpreting and triaging alerts

- ZAP alerts have a **Risk** (High/Medium/Low/Info) and **Confidence**.
- Cross-reference high-risk alerts with the `webpentest` JSON report — agreement
  across two independent tools raises confidence.
- **Mark false positives** in ZAP and always **manually reproduce** before
  reporting (see [methodology](methodology.md) §4).

## 5. Reporting

`Report → Generate Report…` → HTML/Markdown/PDF. Fold ZAP's findings into the
[penetration test report](penetration-test-report.md), de-duplicating against the
toolkit's results and keeping the highest-quality evidence for each issue.
