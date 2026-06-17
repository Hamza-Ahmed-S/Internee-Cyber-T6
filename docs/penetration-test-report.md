# Penetration Test Report — OWASP Juice Shop

**Engagement:** Internee.pk Security Internship — Task 6, Web Application Penetration Testing
**Target:** OWASP Juice Shop (local instance, `http://localhost:3000`)
**Test type:** Grey-box web application penetration test (SQLi, XSS, CSRF focus)
**Tester:** Internee.pk Security
**Report date:** 2026-06-13
**Classification:** Internal — Confidential

> **Why Juice Shop?** The task requires demonstrating penetration testing of
> login pages, user profiles, and APIs and detecting SQLi/XSS/CSRF. Testing the
> live Internee.pk site requires written authorization. **OWASP Juice Shop** is
> the OWASP-endorsed, deliberately vulnerable application built for exactly this
> purpose, so all active testing was performed against a local Juice Shop
> instance. The same methodology and toolkit apply, unchanged, to the real
> Internee.pk staging site **once a signed [Rules of Engagement](rules-of-engagement.md)
> is in place.**

---

## 1. Executive summary

A penetration test was conducted against a local OWASP Juice Shop deployment to
identify injection, cross-site scripting, and request-forgery weaknesses, using
the purpose-built `webpentest` toolkit (automated detection) together with
manual verification in OWASP ZAP and Burp Suite.

The assessment confirmed the application is vulnerable to **SQL Injection
(including a complete authentication bypass), reflected Cross-Site Scripting,
and Cross-Site Request Forgery**, alongside several missing security headers.
These are the highest-impact classes of web vulnerability and, in a real
product, would permit full database compromise and user account takeover.

### Findings at a glance

| ID | Finding | Severity | Status |
|----|---------|----------|--------|
| WPT-01 | SQL Injection — authentication bypass on login | 🔴 Critical | Confirmed |
| WPT-02 | SQL Injection — error-based in product search | 🔴 Critical | Confirmed |
| WPT-03 | Reflected Cross-Site Scripting in search | 🟠 High | Confirmed |
| WPT-04 | CSRF — state-changing requests lack anti-CSRF tokens | 🟡 Medium | Confirmed |
| WPT-05 | Missing Content-Security-Policy header | 🟡 Medium | Confirmed |
| WPT-06 | Session/auth token handling weaknesses | 🟡 Medium | Confirmed |
| WPT-07 | Missing hardening headers (X-Frame-Options, HSTS, etc.) | 🔵 Low | Confirmed |

### Risk posture

> **Overall risk: HIGH.** Two Critical injection findings allow unauthenticated
> data access and admin login. In production these would be priority-zero fixes.

---

## 2. Scope and approach

| Item | Detail |
|------|--------|
| In scope | `http://localhost:3000` (OWASP Juice Shop), all paths and the `/rest` & `/api` endpoints |
| Out of scope | The live `internee.pk` site (no authorization); third-party services |
| Test window | Single session, local |
| Method | Automated scan (`webpentest`) + manual verification (ZAP/Burp) |
| Standards | OWASP WSTG, OWASP Top 10 2021, CVSS v3.1, CWE |

Reproduce the automated portion with:

```bash
docker run --rm -p 3000:3000 bkimminich/juice-shop   # start the target
webpentest scan --target http://localhost:3000 --out out/juice-shop
```

A worked example of the tool's output is included at
[`examples/sample-scan.md`](examples/sample-scan.md).

---

## 3. Detailed findings

Each finding lists CVSS severity, affected location, a technical description,
evidence, impact, and remediation.

---

### WPT-01 — SQL Injection: authentication bypass (Critical)

- **OWASP:** A03:2021 – Injection · **CWE:** CWE-89
- **CVSS v3.1:** 9.8 (Critical) — `AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H`
- **Location:** `POST /rest/user/login` — `email` field

**Description.** The login query concatenates the submitted email directly into
a SQL statement. Submitting the tautology payload below as the email causes the
`WHERE` clause to always evaluate true, returning the first user row (the
administrator) and issuing a valid JWT — **without a password**.

**Evidence.**
```http
POST /rest/user/login HTTP/1.1
Content-Type: application/json

{"email":"' OR 1=1--","password":"anything"}
```
Response: `HTTP/1.1 200 OK` with `{ "authentication": { "token": "eyJ..." } }`,
whereas a bogus-but-syntactically-normal credential returns `401 Unauthorized`.
The underlying query resembles:
```sql
SELECT * FROM Users WHERE email = '' OR 1=1--' AND password = '...'
```

**Impact.** Complete authentication bypass and login as any user, including
admin. From there: full access to the admin functions, all customer records,
and order data. This is the single most severe finding.

**Remediation.**
- Use **parameterized queries / prepared statements** for the credential lookup;
  bind `email` as a parameter — never interpolate it into SQL.
- Verify passwords with a slow, salted hash (bcrypt/argon2) compared in constant
  time.
- Add server-side input validation and a generic "invalid credentials" error.

---

### WPT-02 — SQL Injection: error-based in product search (Critical)

- **OWASP:** A03:2021 – Injection · **CWE:** CWE-89
- **CVSS v3.1:** 9.1 (Critical) — `AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:L`
- **Location:** `GET /rest/products/search?q=`

**Description.** The `q` search parameter is concatenated into a SQLite query.
Injecting a single quote breaks the string literal and the raw database error is
returned to the client — proof the input reaches the query engine unsanitized
and a foothold for UNION-based data extraction.

**Evidence.**
```http
GET /rest/products/search?q=' HTTP/1.1
```
Response contains: `SQLITE_ERROR: unrecognized token: "'"`. Follow-up
`UNION SELECT` payloads (see [`config/payloads/sqli.txt`](../config/payloads/sqli.txt))
can enumerate table data manually.

**Impact.** Read access to arbitrary database contents (users, password hashes,
orders) via UNION-based extraction; potential data modification.

**Remediation.** Parameterize the search query; validate/escape input; **never
return database errors to clients** — log them server-side and return a generic
message.

---

### WPT-03 — Reflected Cross-Site Scripting in search (High)

- **OWASP:** A03:2021 – Injection · **CWE:** CWE-79
- **CVSS v3.1:** 7.4 (High) — `AV:N/AC:L/PR:N/UI:R/S:C/C:L/I:L/A:N`
- **Location:** Search functionality (`/#/search?q=`), reflected into the DOM

**Description.** The search term is rendered back into the page without
contextual output encoding, so an attacker-supplied payload executes as script
in the victim's browser when they open a crafted link.

**Evidence.** A marker-tagged payload such as
`<img src=x onerror=alert('xssMARKER')>` is reflected verbatim and executes.
The toolkit confirms reflection of the raw `<`/`>` characters (not the encoded
`&lt;`/`&gt;`) in an HTML response.

**Impact.** Session/JWT theft, credential harvesting via fake forms, actions
performed as the victim, and defacement — all from a single malicious link.

**Remediation.**
- **Contextually output-encode** all user data written into HTML (entity,
  attribute, JS, and URL encoding as appropriate).
- Use a framework with auto-escaping and avoid `bypassSecurityTrust*` /
  `innerHTML` sinks.
- Deploy a strict **Content-Security-Policy** as defense in depth (see WPT-05).

---

### WPT-04 — CSRF: state-changing requests lack anti-CSRF tokens (Medium)

- **OWASP:** A01:2021 – Broken Access Control · **CWE:** CWE-352
- **CVSS v3.1:** 6.5 (Medium) — `AV:N/AC:L/PR:N/UI:R/S:U/C:N/I:H/A:N`
- **Location:** State-changing endpoints (e.g. profile/basket update)

**Description.** State-changing requests are not protected by an unguessable
per-session anti-CSRF token, and session context is carried in a way that a
cross-site page can trigger. An attacker page can therefore cause a logged-in
victim's browser to perform actions without consent.

**Evidence.** Forms/requests that mutate state contain no `csrf`/`_token`
hidden field, and session cookies are issued without a `SameSite` attribute
(the toolkit's CSRF module flags both conditions).

**Impact.** Unwanted state changes performed as the victim (profile changes,
adding items, etc.). Impact rises sharply if chained with an admin session.

**Remediation.**
- Implement the **synchronizer-token pattern**: issue a per-session token,
  embed it in each state-changing request, and verify it server-side.
- Set session cookies `SameSite=Lax` (or `Strict`), `Secure`, `HttpOnly`.
- For token/JWT-based APIs, require a custom header (e.g. `Authorization`) that
  cross-site forms cannot set, and validate `Origin`/`Referer`.

---

### WPT-05 — Missing Content-Security-Policy (Medium)

- **OWASP:** A05:2021 – Security Misconfiguration · **CWE:** CWE-693
- **CVSS v3.1:** 5.3 (Medium)
- **Location:** All responses (`/`)

**Description.** No `Content-Security-Policy` header is set, so the browser
applies no restriction on script sources. A CSP is the most effective
defense-in-depth control against XSS (WPT-03).

**Remediation.** Deploy a restrictive CSP (e.g. `default-src 'self'`; avoid
`unsafe-inline`/`unsafe-eval`), ideally at the reverse-proxy or middleware layer.

---

### WPT-06 — Session / auth token handling weaknesses (Medium)

- **OWASP:** A07:2021 – Identification & Authentication Failures · **CWE:** CWE-287
- **CVSS v3.1:** 5.4 (Medium)
- **Location:** Authentication / session management

**Description.** Tokens are exposed to client-side script and cookies lack
hardening flags, increasing the blast radius of an XSS finding (a stolen token
grants account access). Weak password policy compounds this.

**Remediation.** Store session tokens in `HttpOnly`, `Secure`, `SameSite`
cookies; enforce short token lifetimes and rotation; enforce a strong password
policy and rate-limit authentication.

---

### WPT-07 — Missing hardening headers (Low)

- **OWASP:** A05:2021 – Security Misconfiguration · **CWE:** CWE-693
- **CVSS v3.1:** 3.7 (Low)
- **Location:** All responses

**Description.** `X-Frame-Options` (clickjacking), `Strict-Transport-Security`
(HTTPS enforcement), and `Referrer-Policy` are absent.

**Remediation.** Set these headers uniformly at the proxy/middleware layer.

---

## 4. Remediation roadmap

| Priority | Findings | Action | Target |
|----------|----------|--------|--------|
| **P0 — immediate** | WPT-01, WPT-02 | Parameterize all SQL; remove DB error leakage | 24–48h |
| **P1 — high** | WPT-03 | Output-encode user data; add CSP | 1 week |
| **P2 — medium** | WPT-04, WPT-05, WPT-06 | Anti-CSRF tokens, cookie flags, CSP, session hardening | 2–3 weeks |
| **P3 — low** | WPT-07 | Add remaining security headers | next release |

After remediation, **retest** by re-running `webpentest scan` and verifying each
finding no longer reproduces.

---

## 5. Conclusion

The target exhibits the full set of vulnerability classes targeted by this
engagement. The injection findings (WPT-01/02) are critical and would, in a real
application, lead directly to full data compromise. The good news for a real
deployment is that every finding here has a well-understood, standard fix —
parameterized queries, output encoding, anti-CSRF tokens, and security headers.
Applying these consistently, plus the data-protection controls in
[data-protection-recommendations.md](data-protection-recommendations.md), would
move the application from **High** to **Low** residual risk.

---

*Appendices:* [Methodology](methodology.md) · [OWASP ZAP guide](owasp-zap-guide.md) ·
[Burp Suite guide](burp-suite-guide.md) · [Vulnerability classes explained](vulnerability-classes.md) ·
[Sample tool output](examples/sample-scan.md)
