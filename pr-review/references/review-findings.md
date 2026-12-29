# Review Findings

## Severity

Use the project's severity scale when available. Otherwise:

- **Critical:** catastrophic compromise, broad sensitive-data exposure, or severe irreversible corruption.
- **High:** serious security weakness, data loss, privilege bypass, or major failure of an important path.
- **Medium:** concrete defect with meaningful but bounded impact.
- **Low:** limited-impact defect or improvement with a clear benefit.
- **Info:** optional observation; use sparingly.

Severity reflects realistic impact and likelihood, not reviewer preference.

## Finding format

**[SEVERITY] Specific title**

- **Location:** Exact changed file and line.
- **Problem:** Evidence-backed explanation.
- **Trigger:** Input, state, or failure that exposes the issue.
- **Impact:** Effect on users, data, security, or operations.
- **Fix:** Smallest practical remediation.

For inline comments, combine the problem, trigger, and impact in one or two concise sentences, then state the needed change.

## Reporting rules

- Report actionable issues tied to the PR; prefer one finding per root cause.
- Do not invent line numbers or attribute unchanged code to the diff.
- Check existing controls before reporting.
- Distinguish confirmed defects from risks needing verification.
- Put blocking findings first.
- If none exist, say: "No actionable findings identified in the reviewed changes."

Recommend **Request changes** for blocking issues, **Comment** for non-blocking findings or important gaps, and **Approve** only when no actionable issue remains and review confidence is sufficient. This is a recommendation, not a submitted review.
