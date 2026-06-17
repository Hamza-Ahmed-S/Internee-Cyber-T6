# Burp Suite — Manual Testing Guide

[Burp Suite](https://portswigger.net/burp) is the industry-standard interception
proxy for web app testing. The **Community Edition** is free and includes
Proxy, Repeater, and a rate-limited Intruder — enough to manually verify every
finding the `webpentest` toolkit reports. (The active **Scanner** is
Professional-only; Community users lean on the manual tools below, which is good
practice anyway — manual verification is what turns a scanner lead into a
confirmed finding.)

> Target a **local OWASP Juice Shop** (`http://localhost:3000`). Only use Burp's
> attacking features against systems you are authorized to test.

## 1. Setup

1. Launch Burp → **Temporary project** → default settings.
2. **Proxy → Options:** confirm the listener on `127.0.0.1:8080`.
3. Use Burp's **embedded browser** (*Proxy → Intercept → Open Browser*) — it is
   pre-configured to proxy through Burp and trust its CA, so no manual cert
   import is needed.
4. Browse to `http://localhost:3000` and exercise the app (login, search,
   profile). Requests populate **Proxy → HTTP history** and the **Target →
   Site map**.

## 2. The core workflow: Proxy → Repeater

1. In **HTTP history**, find an interesting request (e.g. `POST /rest/user/login`).
2. Right-click → **Send to Repeater**.
3. In **Repeater**, modify the request and click **Send** repeatedly to observe
   how the server responds to each change. This is the heart of manual testing.

## 3. Testing the three vulnerability classes

### SQL Injection — authentication bypass (Repeater)
1. Send `POST /rest/user/login` to Repeater.
2. Set the body to:
   ```json
   {"email":"' OR 1=1--","password":"x"}
   ```
3. **Send.** A `200 OK` carrying an `authentication.token` (where valid-looking
   bogus creds return `401`) confirms the bypass — finding **WPT-01**.

### SQL Injection — error-based (Repeater / Intruder)
1. Send `GET /rest/products/search?q=apple` to Repeater.
2. Change `q` to `q='`. A reflected `SQLITE_ERROR` confirms injection (**WPT-02**).
3. To enumerate systematically, **send to Intruder**, mark the `q` value as the
   payload position, and load [`config/payloads/sqli.txt`](../config/payloads/sqli.txt)
   as a simple payload list. Sort results by **response length** to spot
   anomalies. (Community Intruder is throttled but fine for a small list.)

### Reflected XSS (Repeater)
1. Send the search request to Repeater.
2. Set `q` to `<img src=x onerror=alert('xss123')>`.
3. If the response reflects the payload **unencoded** (raw `<img ...>`, not
   `&lt;img`), it is exploitable — finding **WPT-03**. Confirm execution by
   replaying the URL in the embedded browser.

### CSRF (Repeater + manual PoC)
1. Capture a state-changing request (e.g. a profile/basket update).
2. Check it for an anti-CSRF token. If none, use Burp's
   **Engagement tools → Generate CSRF PoC** (Professional) or hand-craft an HTML
   form that auto-submits the same request from a different origin.
3. Load the PoC while logged in; if the action succeeds, CSRF is confirmed
   (**WPT-04**). Also inspect `Set-Cookie` for a missing `SameSite` attribute.

## 4. Useful Burp features

| Tool | Use |
|------|-----|
| **Repeater** | Iterate on a single request — the main manual-testing tool |
| **Intruder** | Automate payload lists across a position (fuzzing) |
| **Decoder** | Encode/decode URL, Base64, HTML entities for crafting payloads |
| **Comparer** | Diff two responses (e.g. baseline vs injected) |
| **Target → Site map** | Review the discovered attack surface |

## 5. Tying it together

Burp confirms, the toolkit and ZAP discover. A typical loop:

```
webpentest scan ──► lead (e.g. "SQLi on /rest/user/login")
        │
        ▼
   Burp Repeater ──► reproduce by hand, capture exact request/response
        │
        ▼
 penetration-test-report.md ──► document with verified evidence
```

Record the verified request/response pairs as evidence in the
[penetration test report](penetration-test-report.md).
