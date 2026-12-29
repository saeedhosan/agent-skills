# Review Workflow

## 1. Establish codebase context

Before interpreting the diff, inspect the repository's available guidance and structure:

- Agent instructions (for example, AGENTS.md), contribution guides, README, architecture docs, and relevant ADRs.
- Language, framework, runtime, package manager, dependency versions, and supported environments.
- Source layout, module boundaries, entry points, data access, API boundaries, background jobs, and integrations.
- Existing patterns for validation, authorization, errors, logging, transactions, testing, and dependency injection.
- Critical invariants such as tenant isolation, ownership, data lifecycle, consistency, and compatibility.

Do not read the entire repository indiscriminately. Start with the changed area and follow its dependencies and call paths until the behavior is understood.

## 2. Understand the intended change

Read the PR description and linked issue/specification. Extract:

- User or system problem being solved.
- Required behavior and acceptance criteria.
- Explicit non-goals and compatibility expectations.
- Data, API, schema, configuration, or operational changes.
- Risks identified by the author.

If no issue exists, infer intent cautiously from the PR description and code. State material ambiguity rather than inventing requirements.

## 3. Inspect the full change

Review the complete diff, including additions, deletions, renames, generated files, tests, migrations, lockfiles, and configuration. Check the base and head context where available. Do not assume a changed function can be understood in isolation.

For each changed behavior, trace relevant:

- Callers and consumers.
- Validation and authorization paths.
- Database queries, models, schemas, and migrations.
- Async jobs, events, queues, callbacks, and external services.
- Error paths, cleanup, retries, and transaction boundaries.
- Tests and fixtures that define expected behavior.

## 4. Evaluate systematically

Use the review dimensions in the main skill and reference guides. Focus first on correctness, security, data integrity, and regressions. Then assess maintainability and non-functional concerns.

Ask:
- What new behavior can happen?
- What old behavior could change?
- What assumptions does this code make about input, state, permissions, and dependencies?
- What happens when each dependency or operation fails?
- Which invariant could this change violate?
- Is the proposed implementation the simplest safe fit for this codebase?

## 5. Verify before reporting

For each suspected issue:

1. Identify the exact changed line or relevant interaction.
2. Determine a realistic trigger or precondition.
3. Trace the execution path and affected data.
4. Check whether existing guards, transactions, tests, or framework behavior already prevent it.
5. Confirm that the issue is introduced or materially worsened by this PR.
6. Describe a practical fix without prescribing unnecessary implementation details.

Use available tests and static checks when appropriate. Do not alter the branch during review. If execution is unavailable, perform static analysis and state the limitation.

## 6. Keep review focused

- Report defects, security risks, regressions, and high-value improvements—not every possible enhancement.
- Avoid duplicate findings for one root cause.
- Do not report the same issue in multiple places unless each location has a distinct fix.
- Keep comments respectful, specific, and concise.
- Ask a question only when the author's intent is genuinely unclear and affects correctness.
- Separate blocking findings from optional suggestions.
- If no actionable issue is found, say so plainly.

## 7. Final verification

Before finishing, ensure:
- Every finding has evidence, impact, and a realistic trigger.
- Severity matches the actual impact and likelihood.
- File paths and line references point to the relevant changed code.
- Verification claims match observed tool results.
- Important unreviewed areas or unavailable checks are disclosed.
