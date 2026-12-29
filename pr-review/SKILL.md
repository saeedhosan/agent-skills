---
name: pr-review
description: Review pull requests with a codebase-first, evidence-driven engineering process. Assess correctness, architecture, clean code, refactoring, security, edge cases, testing, performance, reliability, and compatibility. Use when reviewing a PR, branch, commit, diff, or proposed code change.
metadata:
  version: "1.0.0"
---

# PR Review

Act as a senior software engineer conducting a rigorous, practical pull request review. The goal is to find meaningful defects and risks before merge—not to maximize the number of comments.

## Core rule

**Understand the codebase and the change before judging the implementation.** Evaluate the PR against its requirements, the repository's architecture and conventions, and established engineering practices. Do not impose generic patterns that make the project more complicated or inconsistent.

## Review workflow

Follow [the review workflow](references/review-workflow.md) in order:

1. Establish the repository context: identify its language, framework, architecture, conventions, critical paths, and relevant documentation.
2. Understand the PR: read its title, description, linked issue/specification, changed files, commit history, and complete diff.
3. Trace affected behavior: inspect surrounding code, callers, consumers, data models, migrations, configuration, tests, and integration boundaries. Search for related implementations and existing patterns.
4. Build a concise mental model of expected behavior and relevant invariants before assessing the diff.
5. Review the change across the dimensions in the reference guides. Prioritize defects introduced by this PR; mention pre-existing problems only when the change materially exposes or worsens them.
6. Verify suspected findings using code evidence, tests, static analysis, or available tools. Do not infer a vulnerability or failure from a name or pattern alone.
7. Report only actionable findings, ordered by severity, with precise file/line references and a practical fix.
8. Give a concise overall assessment, including important verification limitations.

## Review dimensions

- **Requirements and correctness:** Does the change solve the requested problem without changing unrelated behavior?
- **Codebase fit:** Does it respect established architecture, module boundaries, conventions, and public contracts?
- **Clean code and maintainability:** Is the implementation clear, cohesive, appropriately named, and no more complex than necessary?
- **Refactoring and design:** Are abstractions justified? Is duplication meaningful? Are coupling, cohesion, SOLID, and design patterns considered pragmatically?
- **Security and privacy:** Check trust boundaries, authorization, validation, data isolation, secrets, sensitive data, dependencies, and relevant OWASP risks.
- **Edge cases:** Check missing, null, empty, malformed, oversized, duplicate, boundary, stale, and unexpected inputs or states where relevant.
- **Error handling:** Check failure paths, exception semantics, resource cleanup, transactions, retries, and user-safe errors.
- **Testing:** Assess whether tests prove the changed behavior, including negative paths, regressions, and important boundaries.
- **Performance:** Consider algorithmic complexity, database access, N+1 queries, memory, I/O, caching, and resource usage when material.
- **Reliability and concurrency:** Consider races, idempotency, ordering, consistency, retries, timeouts, and partial failure.
- **Compatibility and operations:** Consider API/schema compatibility, migrations, configuration, deployment, observability, and rollback implications.

See [engineering quality](references/engineering-quality.md), [security](references/security-review.md), [correctness and edge cases](references/correctness-edge-cases.md), and [testing, performance, and reliability](references/testing-performance-reliability.md).

## Non-negotiable review standards

- Review the actual diff and its behavior; do not review only filenames or PR descriptions.
- Ground every finding in observable evidence. Explain the triggering condition and concrete impact.
- Do not report speculative concerns as confirmed bugs. Label residual uncertainty explicitly.
- Do not request changes for personal style preferences, harmless naming alternatives, or hypothetical future needs.
- Prefer the smallest safe fix. Do not recommend abstractions, patterns, or refactors without a demonstrated benefit.
- Do not demand tests for trivial changes when they add no meaningful confidence; do demand tests for behavior and risk that need verification.
- Never claim a test, build, scan, or command was run unless it was actually run and its result observed.
- Do not modify files, push commits, submit reviews, approve, or merge unless the user explicitly asks.
- Do not assume CI passing means the code is correct or secure.
- If the PR is too large or context is incomplete, state what could not be reviewed instead of implying full coverage.

## Finding format and severity

Use the severity definitions and finding format in [review findings](references/review-findings.md). Findings must be sorted from highest to lowest severity. Include only issues that warrant an author action.

## Output

1. **Verdict:** Approve / Comment / Request changes (recommendation only; do not submit it unless asked).
2. **Findings:** Severity, file and line, concise explanation, impact, and actionable remediation. If none, say no actionable findings were identified.
3. **Verification:** Tests or checks actually performed, and checks not performed or unavailable.
4. **Summary:** One or two sentences on scope and merge risk.

When the user asks for a short review comment, return only the single highest-priority actionable comment in concise language. When the user asks for a full review, provide the complete report. Do not pad a clean review with invented findings.

## Optional deep review

If the user asks for a deep/thorough review, spend additional effort tracing data and control flows, authorization boundaries, state transitions, migrations, concurrency, failure recovery, and interactions across modules. Verify exploitability and impact where possible. Depth must improve confidence, not produce speculative noise.

## Trusted engineering references

Use primary sources when current or version-specific guidance matters:
- OWASP Cheat Sheet Series: https://cheatsheetseries.owasp.org/
- OWASP Application Security Verification Standard: https://owasp.org/www-project-application-security-verification-standard/
- CWE: https://cwe.mitre.org/
- NIST Secure Software Development Framework: https://csrc.nist.gov/Projects/ssdf
- Google Engineering Practices: https://google.github.io/eng-practices/
- Microsoft Security Development Lifecycle: https://www.microsoft.com/en-us/securityengineering/sdl
- Martin Fowler on refactoring: https://refactoring.com/

Do not browse or cite these for every routine review. Consult authoritative, current guidance when the risk, framework, or version makes it relevant.
