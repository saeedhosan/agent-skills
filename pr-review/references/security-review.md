# Security Review

Review the changed code in the context of its trust boundaries, data sensitivity, framework, and deployment model. Focus on reachable risks introduced or exposed by the PR.

## Focus areas

- **Identity and access:** authentication, authorization, ownership, roles, IDOR/BOLA, and privilege boundaries.
- **Input and output:** validation, canonicalization, encoding, injection, and unsafe deserialization.
- **Web and APIs:** CSRF, XSS, SSRF, CORS, rate limits, security headers, and webhook verification where relevant.
- **Data and files:** tenant isolation, sensitive data, secrets, uploads, storage permissions, signed URLs, retention, and deletion.
- **Infrastructure and dependencies:** least privilege, unsafe defaults, vulnerable dependencies, exposed diagnostics, and secret leakage.

Trace untrusted input to privileged operations, queries, file paths, commands, templates, logs, and external requests.

## Evidence standard

For each security finding, establish the affected boundary, realistic preconditions, reachable data or control flow, impact, and why existing protections do not stop it. Do not call a pattern vulnerable without verifying reachability and exploit conditions. Separate confirmed vulnerabilities from defense-in-depth suggestions.

## Trusted references

Use the relevant primary guidance; do not repeat generic checklists when a focused source is available.

- [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/)
- [OWASP Application Security Verification Standard (ASVS)](https://owasp.org/www-project-application-security-verification-standard/)
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [CWE](https://cwe.mitre.org/)
- [NIST Secure Software Development Framework](https://csrc.nist.gov/Projects/ssdf)
- [Official framework security guidance and advisories](https://owasp.org/www-project-top-ten/)

For a dedicated application-wide security audit, use the repository's [OWASP skill](../../owasp/SKILL.md). Keep PR security review scoped to the changed code and its affected paths.
