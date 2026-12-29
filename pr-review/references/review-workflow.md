# Review Workflow

## 1. Understand the repository

Read relevant agent instructions, contribution guidance, architecture docs, and nearby code. Identify the language, framework, module boundaries, critical paths, and conventions. Start with the changed area; do not inspect the whole repository without a reason.

## 2. Understand the change

Read the PR description, linked issue or specification, commits, and complete diff. Identify the intended behavior, acceptance criteria, non-goals, and compatibility expectations. Treat unclear requirements as uncertainty, not facts.

## 3. Trace affected behavior

Follow changed code through relevant callers, consumers, data models, queries, migrations, configuration, jobs, integrations, and tests. Include success paths and failure paths.

## 4. Evaluate and verify

Prioritize correctness, security, data integrity, and regressions. For each suspected issue:

1. Find the relevant changed line or interaction.
2. Identify a realistic trigger.
3. Trace the behavior and its impact.
4. Check existing guards, framework behavior, and tests.
5. Confirm the issue is introduced or worsened by this PR.

Use available tests and static checks when useful. Do not change the branch during review. If execution is unavailable, review statically and say so.

## 5. Report

- Include only actionable defects and material risks.
- Explain evidence, trigger, impact, and a practical fix.
- Avoid duplicate findings and subjective preferences.
- Separate blocking findings from optional suggestions.
- Use precise changed-file locations.
- If no actionable issue is found, say so plainly.

## 6. Final check

Ensure findings are supported, severity is proportionate, locations are accurate, and verification claims match observed results. Disclose important gaps in review coverage.
