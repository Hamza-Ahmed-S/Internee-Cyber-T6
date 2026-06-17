# Data Protection Recommendations for Internee.pk

The task objective is twofold: *identify vulnerabilities* **and** *ensure data
protection*. The [penetration test report](penetration-test-report.md) covers
the first; this document covers the second — the controls that protect user data
even when an individual bug slips through. These recommendations are organized by
the data lifecycle and mapped to the OWASP Top 10 2021.

---

## 1. Fix the confirmed vulnerabilities first

No data-protection program survives an unauthenticated SQL injection. Close the
P0/P1 findings (WPT-01 … WPT-03) before anything else — they each lead directly
to bulk data exposure.

---

## 2. Data in transit

- **Enforce HTTPS everywhere.** Redirect HTTP→HTTPS and send
  `Strict-Transport-Security` (HSTS) so browsers refuse downgrade.
- Use TLS 1.2+ with modern cipher suites; disable legacy protocols.
- Set `Secure` on all cookies so they are never sent over plain HTTP.

## 3. Data at rest

- **Hash passwords** with bcrypt/argon2 (per-user salt). Never store plaintext or
  fast hashes (MD5/SHA-1).
- **Encrypt sensitive fields** (PII, payment references) at the database/disk
  level; manage keys in a secrets manager, not in source or config files.
- **Minimize what you store.** Don't retain data you don't need; don't log
  secrets, tokens, or full PII.

## 4. Access control & authentication (A01, A07)

- Enforce **server-side authorization** on every request — never rely on the UI
  hiding a function. Test for **IDOR** (object references a user shouldn't reach).
- Apply **least privilege** to DB accounts, service accounts, and admin roles.
- Strong password policy, account lockout / rate limiting on login, and
  **multi-factor authentication** for admin and staff accounts.
- Short-lived session tokens; rotate on privilege change; `HttpOnly` + `Secure` +
  `SameSite` cookies.

## 5. Input/output hygiene (A03)

- **Parameterized queries** for all database access (prevents SQLi).
- **Contextual output encoding** for all rendered data (prevents XSS).
- Server-side **input validation** with allow-lists; validate content types and
  sizes on uploads.

## 6. Request-forgery & headers (A01, A05)

- **Anti-CSRF tokens** + `SameSite` cookies on state-changing endpoints.
- Set a baseline of security headers on every response:
  `Content-Security-Policy`, `X-Content-Type-Options: nosniff`,
  `X-Frame-Options: DENY`, `Referrer-Policy`, and HSTS.

## 7. Secrets & configuration (A05, A02)

- Keep secrets out of the repo; use environment variables / a secrets manager.
- Separate config per environment; never reuse production secrets in staging.
- Disable verbose error pages and stack traces in production.

## 8. Dependencies & supply chain (A06)

- Track dependencies and patch known-vulnerable versions (e.g. `npm audit`,
  Dependabot). Many breaches start with an outdated library.

## 9. Logging, monitoring & response (A09)

- Log authentication events, access-control failures, and input-validation
  rejections — **without logging secrets or full PII**.
- Alert on anomalies (spikes in 401/500s, SQL errors, unusual data access).
- Have an incident-response plan (see Internee.pk Task 5) and a way for
  researchers to report issues.

## 10. Privacy & compliance

- Define data **retention and deletion** policies; honor user data requests.
- Obtain consent for data collection; document what is collected and why.
- Restrict and audit who can access customer data internally.

---

## Quick checklist

- [ ] P0/P1 pentest findings remediated and retested
- [ ] HTTPS enforced + HSTS; all cookies `Secure`/`HttpOnly`/`SameSite`
- [ ] Passwords hashed (bcrypt/argon2); sensitive data encrypted at rest
- [ ] All DB access parameterized; all output encoded
- [ ] Server-side authorization on every endpoint; IDOR tested
- [ ] Anti-CSRF tokens on state-changing requests
- [ ] Security headers (CSP, X-Frame-Options, nosniff, Referrer-Policy) set
- [ ] Secrets in a secrets manager, not in code
- [ ] Dependencies patched; `npm audit` clean
- [ ] Security logging + alerting + incident-response plan in place
- [ ] MFA for admin/staff accounts
