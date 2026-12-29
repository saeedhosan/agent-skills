---
name: pr-review
description: Review pull requests with a codebase-first, evidence-driven process. Assess correctness, design, security, tests, performance, and reliability. Use for reviewing PRs, branches, commits, or diffs.
metadata:
  version: "1.0.1"
---

# PR Review

Find meaningful defects and risks before merge. Prioritize evidence and impact over comment count.

## Principles

- Understand the repository, requirements, and changed behavior before judging the diff.
- Follow existing conventions unless they create a concrete problem.
- Report actionable, evidence-backed issues—not preferences or speculation.
- Prefer the smallest safe fix; avoid unrelated redesigns.
- Never claim checks were run unless you observed the results.
- Do not modify code, push, submit a review, approve, or merge unless explicitly asked.

## Workflow

Follow [the review workflow](references/review-workflow.md):

1. Read repository guidance and understand its architecture and conventions.
2. Read the PR description, linked issue, commit history, and complete diff.
3. Trace changed behavior through callers, data, integrations, and tests.
4. Check relevant dimensions below, prioritizing correctness, security, and regressions.
5. Verify suspected issues against code and available checks.
6. Report only actionable findings with precise locations and practical fixes.
7. State the review recommendation and verification limits.

## Review dimensions

- **Correctness:** requirements, behavior, state transitions, and regressions.
- **Design:** architecture, boundaries, cohesion, coupling, and codebase fit.
- **Maintainability:** clarity, naming, complexity, duplication, and justified abstractions.
- **Security:** trust boundaries, authentication, authorization, validation, data isolation, and exposure risks. See [security review](references/security-review.md).
- **Edge cases:** missing, malformed, duplicate, stale, boundary, and unexpected inputs or states.
- **Error handling:** failure paths, cleanup, transactions, retries, and safe errors.
- **Testing:** meaningful coverage of changed behavior and important failure paths.
- **Performance:** complexity, database access, allocations, I/O, and resource usage when material.
- **Reliability:** concurrency, idempotency, ordering, timeouts, and partial failures.
- **Compatibility:** APIs, schemas, configuration, dependencies, deployment, and rollback.

Use the focused guides for [engineering quality](references/engineering-quality.md), [correctness](references/correctness-edge-cases.md), [testing and reliability](references/testing-performance-reliability.md), and [finding format](references/review-findings.md).

## Reporting standards

- Tie each finding to a realistic trigger, observable evidence, and concrete impact.
- Confirm that the issue is introduced or materially worsened by the change.
- Check existing safeguards before reporting a concern.
- Avoid duplicate findings and subjective style comments.
- Map severity to the project's convention when one exists.
- If context or execution is unavailable, state the limitation instead of implying full verification.
- Do not pad a clean review with hypothetical findings.

## Output

1. **Verdict:** Approve / Comment / Request changes (recommendation only).
2. **Findings:** Severity, changed file and line, trigger, impact, and practical fix. If none, say so.
3. **Verification:** Checks actually performed and checks unavailable or not run.
4. **Summary:** Scope and overall merge risk in one or two sentences.

For a request for a short review comment, return only the highest-priority actionable comment. For a full review, provide the complete report.

## Deep review

When asked for a deep review, trace data and control flows, authorization boundaries, state transitions, migrations, concurrency, and failure recovery in greater detail. Verify exploitability and impact; do not add speculative noise.
