# Security Review

Review security in the context of the application's actual trust boundaries, data sensitivity, deployment model, and framework. Use OWASP ASVS and Cheat Sheets, CWE, NIST SSDF, and official framework/vendor guidance when relevant.

## Threat and trust boundaries

Identify:
- Untrusted inputs: HTTP requests, uploads, messages, webhooks, CLI input, imported data, and third-party responses.
- Identity and privilege boundaries: users, roles, service accounts, internal services, and administrators.
- Data boundaries: tenant, owner, organization, project, and resource-level access.
- Sensitive data: credentials, tokens, personal data, payment data, documents, and internal metadata.

Trace how untrusted data reaches privileged operations, queries, file paths, templates, commands, logs, and external network requests.

## Core checks

- **Authentication:** session/token validation, expiry, revocation, MFA flows, credential handling, and account recovery.
- **Authorization:** server-side enforcement, resource ownership, role checks, IDOR/BOLA, privilege escalation, and deny-by-default behavior.
- **Input handling:** validation, canonicalization, output encoding, parameterized queries, safe deserialization, and injection risks.
- **Web/API security:** CSRF, XSS, SSRF, CORS, security headers, rate limits, request size limits, and webhook signature verification as applicable.
- **Data protection:** encryption in transit and at rest where required, secret management, least privilege, retention, deletion, and accidental exposure.
- **File handling:** type/content validation, size limits, safe names and paths, storage permissions, malware considerations, and signed URL scope/expiry.
- **Multi-tenancy:** tenant scoping in reads, writes, caches, queues, background jobs, search, storage, and exports. Verify that identifiers cannot cross tenant boundaries.
- **Database:** least-privilege access, parameterization, migration safety, sensitive fields, transactions, and unsafe raw queries.
- **Dependencies and supply chain:** known vulnerable packages, suspicious install scripts, unpinned or untrusted sources, and lockfile changes.
- **Configuration and operations:** debug mode, exposed diagnostics, permissive permissions, secret leakage, unsafe defaults, and logging of sensitive values.

## Evidence standard

A security finding should identify:
1. The affected trust or privilege boundary.
2. The attacker's required access and realistic preconditions.
3. The vulnerable data/control flow.
4. The security impact.
5. Why existing controls do not prevent it.
6. A concrete mitigation.

Do not label code vulnerable merely because it uses a potentially risky API. Verify reachability, input control, framework protections, and exploit conditions. Distinguish confirmed vulnerabilities from defense-in-depth recommendations.

## Security references

- OWASP Cheat Sheet Series: https://cheatsheetseries.owasp.org/
- OWASP ASVS: https://owasp.org/www-project-application-security-verification-standard/
- OWASP Top 10: https://owasp.org/www-project-top-ten/
- CWE: https://cwe.mitre.org/
- NIST SSDF: https://csrc.nist.gov/Projects/ssdf
- Official framework security documentation and advisories for the project's actual versions.
