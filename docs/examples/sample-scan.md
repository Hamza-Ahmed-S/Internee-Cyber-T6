# Web Application Penetration Test — Scan Report

- **Target:** http://127.0.0.1:62071
- **Started:** 2026-06-12T20:34:57Z
- **Finished:** 2026-06-12T20:34:58Z
- **Modules run:** sqli, xss, csrf, headers
- **Requests sent:** 67

## Summary

| Severity | Count |
|----------|-------|
| 🔴 Critical | 2 |
| 🟠 High | 1 |
| 🟡 Medium | 3 |
| 🔵 Low | 2 |
| ⚪ Informational | 1 |
| **Total** | **9** |

## Findings

### 1. Error-based SQL Injection

- **Severity:** 🔴 Critical
- **Confidence:** Firm
- **Endpoint:** `GET /rest/products/search?q=`
- **OWASP:** A03:2021 – Injection
- **CWE:** CWE-89
- **Detected by module:** `sqli`

**Description**

User input in the 'q' parameter is concatenated into a SQL query. A breaking payload produced a database error in the response (matched: 'sqlite_error'), confirming the input reaches the query engine unsanitized. An attacker can read or modify arbitrary database contents.

**Evidence**

```http
GET http://127.0.0.1:62071/rest/products/search?q='
```

- Payload: `'`
- Detail: Response contained SQL error fragment: 'sqlite_error'

Response snippet:

```
SQLITE_ERROR: unrecognized token: "'"
```

**Remediation**

Use parameterized queries / prepared statements for every database call. Never build SQL by string concatenation. Add an allow-list input validation layer and ensure DB errors are not returned to clients.

---

### 2. SQL Injection authentication bypass

- **Severity:** 🔴 Critical
- **Confidence:** Certain
- **Endpoint:** `POST /rest/user/login`
- **OWASP:** A03:2021 – Injection
- **CWE:** CWE-89
- **Detected by module:** `sqli`

**Description**

The login endpoint is vulnerable to SQL injection. A tautology payload in the 'email' field bypassed authentication and returned a valid session/token without valid credentials. An attacker can log in as any user, including administrators.

**Evidence**

```http
POST http://127.0.0.1:62071/rest/user/login
```

- Payload: `email=' OR 1=1--`
- Detail: Bogus credentials were rejected but the injection payload was accepted (HTTP 200).

Response snippet:

```
{"authentication": {"token": "eyJFAKE.jwt.token"}}
```

**Remediation**

Authenticate using parameterized queries and a constant-time password hash comparison (bcrypt/argon2). The credential lookup must bind the username as a parameter, never interpolate it into the SQL string.

---

### 3. Reflected Cross-Site Scripting (XSS)

- **Severity:** 🟠 High
- **Confidence:** Firm
- **Endpoint:** `GET /search?q=`
- **OWASP:** A03:2021 – Injection
- **CWE:** CWE-79
- **Detected by module:** `xss`

**Description**

Input in the 'q' parameter is reflected into the HTML response without output encoding. The injected script payload was returned verbatim, so an attacker can execute arbitrary JavaScript in a victim's browser (session theft, credential capture, defacement) via a crafted link.

**Evidence**

```http
GET http://127.0.0.1:62071/search?q=<script>alert('xssd9325c25')</script>
```

- Payload: `<script>alert('xssd9325c25')</script>`
- Detail: Payload reflected unencoded in an HTML response.

Response snippet:

```
<html><body><h1>Results for <script>alert('xssd9325c25')</script></h1></body></html>
```

**Remediation**

Contextually output-encode all user data when writing it into HTML (HTML-entity, attribute, JS, and URL encoding as appropriate). Prefer a templating engine with auto-escaping, and add a Content-Security-Policy as defense in depth.

---

### 4. CSRF: state-changing form without anti-CSRF token

- **Severity:** 🟡 Medium
- **Confidence:** Firm
- **Endpoint:** `POST /profile/update`
- **OWASP:** A01:2021 – Broken Access Control
- **CWE:** CWE-352
- **Detected by module:** `csrf`

**Description**

The POST form on '/profile' (action '/profile/update') has no anti-CSRF token field. If the action relies only on the session cookie, an attacker can host a page that auto-submits this form, causing the victim's browser to perform the action without their consent.

**Evidence**

```http
GET http://127.0.0.1:62071/profile
```

- Payload: `(none)`
- Detail: Form fields found: email, bio — no token field present.

**Remediation**

Implement the synchronizer-token pattern: issue a per-session (or per-request) unguessable token, embed it as a hidden field, and verify it server-side on every state-changing request. Set session cookies with 'SameSite=Lax' or 'Strict' as defense in depth.

---

### 5. Missing security header: Content-Security-Policy

- **Severity:** 🟡 Medium
- **Confidence:** Certain
- **Endpoint:** `GET /`
- **OWASP:** A05:2021 – Security Misconfiguration
- **CWE:** CWE-693
- **Detected by module:** `headers`

**Description**

The response does not set the 'Content-Security-Policy' header. Restricts which scripts/resources load — a key defense-in-depth control against XSS.

**Evidence**

```http
GET http://127.0.0.1:62071/
```

- Payload: `(none)`
- Detail: 'Content-Security-Policy' not present in response headers.

**Remediation**

Set the 'Content-Security-Policy' response header on all responses (ideally at the reverse proxy or framework middleware layer so coverage is uniform).

---

### 6. Missing security header: Strict-Transport-Security

- **Severity:** 🟡 Medium
- **Confidence:** Certain
- **Endpoint:** `GET /`
- **OWASP:** A05:2021 – Security Misconfiguration
- **CWE:** CWE-693
- **Detected by module:** `headers`

**Description**

The response does not set the 'Strict-Transport-Security' header. Forces HTTPS and prevents protocol-downgrade attacks.

**Evidence**

```http
GET http://127.0.0.1:62071/
```

- Payload: `(none)`
- Detail: 'Strict-Transport-Security' not present in response headers.

**Remediation**

Set the 'Strict-Transport-Security' response header on all responses (ideally at the reverse proxy or framework middleware layer so coverage is uniform).

---

### 7. Session cookie without SameSite attribute

- **Severity:** 🔵 Low
- **Confidence:** Certain
- **Endpoint:** `GET /`
- **OWASP:** A05:2021 – Security Misconfiguration
- **CWE:** CWE-1275
- **Detected by module:** `csrf`

**Description**

The cookie 'session' appears to be a session cookie but is set without a 'SameSite' attribute. Browsers may then send it on cross-site requests, enabling CSRF.

**Evidence**

```http
GET http://127.0.0.1:62071/
```

- Payload: `(none)`
- Detail: Set-Cookie: session=abc123; Path=/; HttpOnly

**Remediation**

Set session cookies with 'SameSite=Lax' (or 'Strict'), 'Secure', and 'HttpOnly'. Combine with anti-CSRF tokens for state-changing endpoints.

---

### 8. Missing security header: X-Frame-Options

- **Severity:** 🔵 Low
- **Confidence:** Certain
- **Endpoint:** `GET /`
- **OWASP:** A05:2021 – Security Misconfiguration
- **CWE:** CWE-693
- **Detected by module:** `headers`

**Description**

The response does not set the 'X-Frame-Options' header. Prevents the page from being framed (clickjacking protection).

**Evidence**

```http
GET http://127.0.0.1:62071/
```

- Payload: `(none)`
- Detail: 'X-Frame-Options' not present in response headers.

**Remediation**

Set the 'X-Frame-Options' response header on all responses (ideally at the reverse proxy or framework middleware layer so coverage is uniform).

---

### 9. Missing security header: Referrer-Policy

- **Severity:** ⚪ Informational
- **Confidence:** Certain
- **Endpoint:** `GET /`
- **OWASP:** A05:2021 – Security Misconfiguration
- **CWE:** CWE-693
- **Detected by module:** `headers`

**Description**

The response does not set the 'Referrer-Policy' header. Controls how much referrer information is leaked to other origins.

**Evidence**

```http
GET http://127.0.0.1:62071/
```

- Payload: `(none)`
- Detail: 'Referrer-Policy' not present in response headers.

**Remediation**

Set the 'Referrer-Policy' response header on all responses (ideally at the reverse proxy or framework middleware layer so coverage is uniform).

---
