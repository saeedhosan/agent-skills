---
name: job-apply
description: Tailor the user's resume to one job posting as a clean, 1-page, ATS-optimized resume with XYZ-formula impact bullets and a human tone. Use when the user runs /job-apply with a job URL, pasted job description, or browser tab, or asks to tailor their resume for a specific job.
---

# Job Apply

Turn the master resume into a 1-page resume tailored to one job. It must score as a strong ATS match, read well to a recruiter in a 10-second scan, and sound like a person wrote it.

## Usage

- `/job-apply [job URL]`
- `/job-apply [pasted job description]`
- `/job-apply` or `/job-apply tab` — use the job open in the current browser tab

## Source of truth

- Read `references/master-resume.md` (relative to this skill folder). It is the primary source for facts about the candidate.
- `references/resume-bullets.md` holds reserve bullets. Use one only when the master has no bullet, or only a weak one, for a `must` keyword or key responsibility. Follow that file's "When to use" rules. Its "Verify before use" items need the user's confirmation first.
- Never invent or inflate metrics, tools, titles, dates, team sizes, or scope. Never add a skill listed under "Not experienced".
- A tailored bullet may reword, merge, or trim master or reserve bullets, but every claim must trace to a line in one of those two files.
- Every bullet must be something the user can explain in an interview: the problem, their part, the fix, and the result.
- If a bullet needs a number the master lacks, ask the user once, batched with any other questions. If there is no answer, write it without a number.
- When the user supplies a new fact or metric, suggest adding it to `master-resume.md`.

## Step 1 — Get the job

- URL: WebFetch. If blocked or empty (LinkedIn, JS-heavy ATS), open it in the browser and read the page text. If still unreadable, ask for the pasted job description.
- Tab: read the active browser tab's text.
- Pasted: use as-is.
- Extract: company, exact job title, seniority, must-have skills, nice-to-have skills, responsibilities, domain, and the business problems the role solves.

## Step 2 — ATS keyword map

Build a keyword list before writing anything:

1. Hard skills and tools from the job (languages, frameworks, databases, cloud, practices like CI/CD or TDD). Tag each `must` or `nice`.
2. Role phrases repeated in the job (e.g. "multi-tenant SaaS", "API design", "ownership").
3. For each keyword, mark `covered` (explicit master evidence), `reserve` (evidence only in `resume-bullets.md`), `adjacent` (related evidence; use honest wording only), or `missing`.

Fit gate: if fewer than half the `must` keywords are covered, stop. Report the gaps in a few lines and ask whether to continue anyway.

## Step 3 — ATS match rules

- Use the job's exact spelling for every covered keyword (`Node.js`, not `Node`; `PostgreSQL`, not `Postgres`, if that's what the job says).
- Write the acronym and the full term once each for key terms (e.g. "Continuous Integration (CI/CD)", "Role-Based Access Control (RBAC)").
- Place every covered `must` keyword in at least one experience bullet, not only in Skills. Put the top 3–5 in the summary too.
- Headline: match the job title when the master supports it (e.g. "Senior Backend Engineer | Laravel, Node.js"). Never claim a seniority the master can't support.
- Target: at least 80% of `must` keywords covered. Keyword stuffing is forbidden: no keyword lists inside bullets, no hidden text, no repeating a term more than 3 times.
- Never add a `missing` keyword to satisfy the ATS.

## Step 4 — Select content

- Header: name, headline, location (Dhaka, Bangladesh · Remote), email, phone, LinkedIn, GitHub.
- Summary: 2–3 lines. Years of experience, the role's core stack, and 1–2 proof points with numbers. No adjectives about personality.
- Skills: 4–6 grouped lines. Order the groups and the items in each group by job relevance. Drop items the job doesn't care about.
- Experience: reverse chronological. Bright gets 4–5 bullets, Etihadsouq 3–4, Fiverr 2–3. Rank bullets by job relevance, then by impact.
- Projects: include Sendocs or open source only if they cover a `must` keyword that experience doesn't, or the role is SaaS/security focused. Maximum 2 bullets.
- Education & Certifications: always one line each.

## Step 5 — Write bullets (Google XYZ formula)

- Shape: "Accomplished [X] as measured by [Y], by doing [Z]." Lead with the result, then the method.
  - Good: "Cut AI campaign query time from ~850ms to ~150ms by adding composite indexes after EXPLAIN analysis."
  - Bad: "Responsible for optimizing database queries using indexes."
- Y must be a real metric from the master. Prefer business impact: revenue, orders, users, throughput, latency, cost, time saved, incidents, security risk removed.
- Where no metric exists, state a concrete outcome ("prevented cross-tenant data access") instead of a vague one.
- One idea per bullet. 1–2 lines each. Every bullet starts with a different strong past-tense verb (Cut, Built, Increased, Prevented, Moved, Integrated, Fixed, Designed, Mentored).
- Write for a recruiter first: what changed for the business, then the tech that did it.

## Step 6 — Human tone (no AI signs)

- Banned words and phrases: spearheaded, leveraged, utilized, robust, seamless, cutting-edge, state-of-the-art, innovative, passionate, results-driven, dynamic, synergy, delve, tapestry, landscape, realm, pivotal, meticulous, holistic, empower, elevate, foster, streamline (unless the job uses it), "in today's fast-paced", "proven track record", "responsible for", "helped to".
- No em dashes in bullets or summary. Use commas or periods.
- No triplets of adjectives, no rhetorical framing, no "not only ... but also".
- Vary bullet length and rhythm. Plain words a senior engineer would say out loud.
- No first-person pronouns. No exclamation marks.

## Step 7 — Format (ATS-safe, clean)

- Single column. No tables, text boxes, columns, icons, images, graphs, or skill bars.
- Standard section headings, in this order: Summary, Technical Skills, Professional Experience, Projects (optional), Education & Certifications.
- Font: Calibri, Arial, or Helvetica. Body 10.5–11 pt, name 16–18 pt, headings 12 pt. Margins 0.5–0.75 in. Plain round bullets.
- Dates as `Mon YYYY – Mon YYYY` on the same line as the role.
- Contact details in the body, not the document header/footer.
- Links as plain text (linkedin.com/in/saeedhosan), also hyperlinked.

## Step 8 — Build files

- Build a `.docx` (use the docx skill if available), then convert to PDF (e.g. `soffice --headless --convert-to pdf`).
- File names: `Saeed_Hosan_Resume_<Company>.docx` and `.pdf`.
- If the user asks for Google Docs, create it there instead and export the PDF.

## Step 9 — Quality checks (do all before delivering)

1. **1 page:** check the PDF page count (e.g. `pdfinfo`). If over, cut the lowest-ranked bullet or skill item and rebuild. Never go below 10.5 pt body or 0.5 in margins to fit.
2. **ATS parse:** extract PDF text (e.g. `pdftotext -layout`). Confirm reading order is correct, headings are present, and no characters are garbled.
3. **Keyword coverage:** count covered `must` keywords that appear in the extracted text. Below 80% with covered keywords left unused → revise.
4. **Tone scan:** search the text for every banned word and em dash. Fix any hit.
5. **Truth check:** every bullet maps to a master or reserve line. Remove anything that doesn't, and any "Verify before use" item the user hasn't confirmed.
6. **Recruiter scan:** the top third of the page alone should show title match, years, core stack, and one strong number.

## Output

Deliver the PDF and DOCX, then only this:

```md
## [Company] — [Job title]

- ATS match: [X of Y] must-have keywords
- Missing: [must-haves not covered, comma-separated, or "None"]
- Reserve used: [reserve bullets used, a few words each, or "None"]
- Changes:
  - [what was added, reordered, or cut — 3–5 short lines]
- Ask: [any metric or fact needed to strengthen a bullet, or omit this line]
```

## Rules

- Never fabricate experience, metrics, or keywords.
- Never exceed 1 page.
- Never deliver without running all Step 9 checks.
- Keep chat output to the format above. No long explanations.
