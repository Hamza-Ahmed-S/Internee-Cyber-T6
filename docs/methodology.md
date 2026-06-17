# Penetration Testing Methodology

This engagement follows a structured, repeatable methodology aligned to the
**OWASP Web Security Testing Guide (WSTG)** and the **PTES** (Penetration
Testing Execution Standard) phases, focused on the three vulnerability classes
called out in the task: **SQL Injection, XSS, and CSRF**. The `webpentest`
toolkit automates the detection step; the phases below place that automation in
the context of a complete test.

```
 1. Pre-engagement   2. Recon &        3. Vulnerability    4. Exploitation/
    & scoping     →     mapping      →     detection      →   verification    →
 ┌──────────────┐   ┌──────────────┐   ┌──────────────┐   ┌──────────────┐
 │ RoE signed,  │   │ enumerate    │   │ automated +  │   │ confirm true │
 │ scope fixed  │   │ endpoints,   │   │ manual tests │   │ positives,   │
 │              │   │ params, auth │   │ (this tool)  │   │ assess impact│
 └──────────────┘   └──────────────┘   └──────────────┘   └──────────────┘
                                                                  │
                                                  5. Reporting & remediation
                                                  ┌──────────────────────────┐
                                                  │ rank by severity, write   │
                                                  │ findings, retest fixes    │
                                                  └──────────────────────────┘
```

## 1. Pre-engagement & scoping

- Agree scope, targets, testing window, and constraints in the
  [Rules of Engagement](rules-of-engagement.md).
- For practice, the target is a **local OWASP Juice Shop** instance — no
  authorization needed because it runs on your own machine.
- Confirm you will **not** test the live Internee.pk site without a signed RoE.

## 2. Reconnaissance & mapping

Goal: build a map of the attack surface.

- **Spider / crawl** the application (OWASP ZAP spider, Burp crawl, or manual
  navigation) to enumerate pages, forms, and parameters.
- **Identify entry points:** every place user input enters the app — query
  strings, form fields, JSON API bodies, headers, cookies.
- **Map the tech stack:** framework, database, server headers, client-side
  framework (Juice Shop is Angular + Node/Express + SQLite).
- **Catalog authentication flows:** login, registration, password reset,
  session/token handling.

The toolkit's [`config/targets/juice-shop.yaml`](../config/targets/juice-shop.yaml)
records the key endpoints discovered for Juice Shop.

## 3. Vulnerability detection (automated)

Run the scanner against the mapped target:

```bash
webpentest scan --target http://localhost:3000 --out out/juice-shop
```

Each module implements a focused, low-noise technique:

| Class | Technique | What confirms it |
|-------|-----------|------------------|
| **SQL Injection** | Error-based: inject `'`, `"`, `')` into parameters | A database error string is reflected in the response |
| **SQL Injection** | Auth bypass: tautology (`' OR 1=1--`) in login fields | Bogus creds rejected, but the injection returns a session/token |
| **XSS (reflected)** | Inject marker-tagged `<script>`/`<svg>` payloads | The payload is reflected **unencoded** in an HTML response |
| **CSRF** | Parse POST forms; inspect session cookies | A state-changing form has no anti-CSRF token; cookie lacks `SameSite` |
| **Security headers** | One request to `/`, check response headers | A hardening header (CSP, HSTS, etc.) is absent |

Why these techniques: they produce **high-confidence, evidence-backed** results
with minimal traffic, which is exactly what you want when testing a system you
must not disrupt. They are intentionally conservative — they do not attempt
destructive UNION dumps or time-based blind extraction automatically (those are
listed in [`config/payloads/sqli.txt`](../config/payloads/sqli.txt) for guided
manual follow-up).

## 4. Exploitation & verification (manual)

Automated findings are **leads**, not conclusions. For each:

- **Reproduce manually** in Burp Repeater or the browser to rule out false
  positives.
- **Assess real impact:** can the SQLi read the users table? Does the XSS fire
  in a real browser and steal a session cookie? Can the CSRF actually change
  another user's data?
- **Capture minimal proof** — a screenshot or a single record — never bulk data.

See the [OWASP ZAP guide](owasp-zap-guide.md) and
[Burp Suite guide](burp-suite-guide.md) for the manual workflow.

## 5. Risk rating

Findings are rated using severity bands aligned to **CVSS v3.1**:

| Severity | CVSS band | Meaning |
|----------|-----------|---------|
| Critical | 9.0–10.0 | Full data/system compromise (e.g. SQLi auth bypass) |
| High | 7.0–8.9 | Serious impact (e.g. stored/reflected XSS, account takeover) |
| Medium | 4.0–6.9 | Meaningful weakness needing user interaction or conditions |
| Low | 0.1–3.9 | Minor / defense-in-depth gap |
| Info | 0.0 | Hardening recommendation, no direct exploit |

## 6. Reporting & remediation

- Produce the [penetration test report](penetration-test-report.md): executive
  summary, findings (description, evidence, impact, remediation), and a
  prioritized remediation plan.
- **Retest** after fixes: re-run `webpentest scan` and verify each finding is
  resolved.
- Track residual risk and agree a remediation timeline with the owner.

## Coverage & limitations

This toolkit deliberately covers the **three named vulnerability classes plus a
header baseline**. It is **not** a full DAST suite. A complete assessment also
covers: access control (IDOR), authentication/session management, business logic
flaws, SSRF, file upload, deserialization, and stored XSS — typically with OWASP
ZAP/Burp plus manual testing. The toolkit is designed to slot alongside those,
not replace them.
