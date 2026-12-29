# Review Findings and Severity

## Severity levels

Use the highest level justified by realistic impact and likelihood. Severity describes the issue's consequence, not how strongly the reviewer feels about it.

- **Critical:** A broadly exploitable or catastrophic issue, such as unauthenticated compromise, widespread sensitive-data exposure, or irreversible severe data corruption. Immediate blocking.
- **High:** A serious security weakness, data loss/corruption, privilege bypass, or major user-facing failure affecting an important path. Blocking.
- **Medium:** A concrete correctness, reliability, compatibility, or performance defect with meaningful but bounded impact. Usually should be fixed before merge when it affects expected behavior.
- **Low:** A limited-impact defect or worthwhile improvement with a clear benefit. Non-blocking unless project policy says otherwise.
- **Info:** A non-blocking observation or optional suggestion. Use sparingly; do not disguise subjective preference as a finding.

If the project uses GitHub's P0–P3 or another scale, map findings to that convention and explain only when needed.

## Finding format

Each finding should contain:

**[SEVERITY] Short, specific title**

- **Location:** Exact changed file and line(s).
- **Problem:** What is wrong, with evidence from the code.
- **Trigger:** The concrete input, state, request, or failure that exposes it.
- **Impact:** What happens to users, data, security, or operations.
- **Fix:** The smallest practical remediation.

For a concise inline comment, combine problem, trigger, and impact into one or two sentences, then state the needed change. Phrase it respectfully and directly.

## Reporting rules

- Findings must be actionable and tied to the PR.
- Prefer one finding per root cause.
- Do not report issues already prevented by an existing control.
- Do not invent line numbers or cite unchanged code as though it were changed.
- Distinguish confirmed defects from risks that need verification.
- Put blocking findings first.
- If there are no actionable findings, say: "No actionable findings identified in the reviewed changes."

## Recommendation

- **Request changes:** At least one Critical or High finding, or a Medium issue that makes the change unsafe or incorrect to merge.
- **Comment:** No blocking issue, but there are non-blocking findings or important verification gaps.
- **Approve:** No actionable findings and sufficient review confidence for the scope. This is a recommendation only; never submit an approval unless explicitly asked.
