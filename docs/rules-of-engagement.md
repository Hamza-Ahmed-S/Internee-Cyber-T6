# Rules of Engagement (RoE) — Web Application Penetration Test

> **Template.** This document defines the authorization and boundaries for a
> penetration test. It must be **completed and signed by an authorized
> Internee.pk representative before any testing of a non-public / production
> system begins.** A copy of the signed RoE is referenced when scanning a remote
> target (`webpentest scan --i-have-authorization --roe <path>`).

For the OWASP Juice Shop practice target running on `localhost`, no signature is
required — it is a deliberately vulnerable application you run on your own
machine. This template exists so the same workflow scales to the real
Internee.pk staging environment **with permission**.

---

## 1. Authorization

| Field | Value |
|-------|-------|
| Client / system owner | Internee.pk |
| Authorizing party (name, title) | __________________________ |
| Tester(s) | __________________________ |
| Authorization date | __________________________ |
| Engagement reference / ticket | __________________________ |

By signing, the authorizing party confirms they have the authority to permit
security testing of the in-scope systems listed below.

**Authorized signature:** __________________________  **Date:** ____________

---

## 2. Scope

### In scope
List the exact hosts, URLs, and APIs that may be tested. Anything not listed is
**out of scope**.

| # | Target (host / URL) | Environment | Notes |
|---|---------------------|-------------|-------|
| 1 | `https://staging.internee.pk` | Staging | Example only — replace |
| 2 | `https://staging.internee.pk/api/*` | Staging API | |

### Explicitly out of scope
- Production systems serving real customers (unless separately authorized).
- Third-party services and SaaS providers (payment gateways, email, CDNs).
- Physical security, social engineering of staff, and phishing — unless added
  in writing.
- Any host not enumerated in the "In scope" table.

---

## 3. Testing window

| Field | Value |
|-------|-------|
| Start date/time | __________________________ |
| End date/time | __________________________ |
| Permitted hours | e.g. 20:00–06:00 PKT (off-peak) |
| Time zone | PKT (UTC+5) |

---

## 4. Rules and constraints

- **Allowed:** automated scanning (SQLi, XSS, CSRF, security headers), manual
  verification, authenticated testing with provided test accounts.
- **Rate limiting:** automated tools must throttle requests (this toolkit
  defaults to ≤ 8 requests/second) to avoid degrading service.
- **Not allowed without separate written approval:**
  - Denial-of-Service / stress / load testing.
  - Destructive actions (mass data deletion, defacement).
  - Exfiltration of real customer personal data. If a vulnerability exposes
    real data, stop, record the minimum proof needed, and report immediately.
  - Pivoting to systems outside the in-scope list.
  - Modifying other users' data beyond a single benign proof-of-concept.

---

## 5. Test data and accounts

| Account | Username | Role | Provided by |
|---------|----------|------|-------------|
| Test user A | __________ | standard | client |
| Test user B | __________ | admin | client |

Use only the test accounts provided. Do not attempt to access real user
accounts.

---

## 6. Communication and escalation

| Role | Name | Contact | When to contact |
|------|------|---------|-----------------|
| Primary client contact | _______ | _______ | scheduling, scope questions |
| Emergency / "stop testing" contact | _______ | _______ (24/7) | service degradation, critical finding |
| Lead tester | _______ | _______ | status, findings |

**Critical finding protocol:** any vulnerability that exposes real customer
data, allows account takeover, or risks service availability is reported to the
emergency contact **within 1 hour** of confirmation, before continuing.

---

## 7. Data handling

- All findings, screenshots, and scan output are **confidential** and stored
  encrypted.
- Any captured data is the minimum required to evidence a finding; no bulk
  customer data is retained.
- Scan artifacts are deleted within ____ days of report delivery, on request.
- The final report is shared only with named client recipients.

---

## 8. Liability and "get out of jail" statement

Testing is performed in good faith under this authorization. The tester is not
liable for incidental disruption caused by testing performed within these rules.
This signed document serves as evidence of authorization should testing activity
be detected by monitoring systems.

---

*Internee.pk — Task 6, Web Application Penetration Testing. Version 1.0.*
