---
name: job-apply
description: Tailor the user's resume to one job posting as a clean, 1-page, ATS-optimized resume with XYZ-formula impact bullets and a human tone. Use when the user runs /job-apply with a job URL, pasted job description, or browser tab, or asks to tailor their resume for a specific job.
metadata:
  version: "1.0.0"
---

# Job Apply

Turn the master resume into a resume of at most `max_pages` pages tailored to one job. It must score as a strong ATS match, read well to a recruiter in a 10-second scan, and sound like a person wrote it.

## Usage

- `/job-apply [job URL]`
- `/job-apply [pasted job description]`
- `/job-apply` or `/job-apply tab` — use the job open in the current browser tab

## Data

Paths are relative to this skill's folder. If a file is missing, stop and tell the user to run `/job-setup setup job-apply`.

- `../job-setup/user/profile.yaml` — name and contact details for the header
- `user/master-resume.md` — every true fact about the candidate
- `user/resume-bullets.md` — reserve bullets (optional)
- `user/config.yaml` — `file_name`, `max_pages`

## Setup

Files: `user/master-resume.md`, `user/resume-bullets.md`, `user/config.yaml` (templates in `templates/`).

1. Ask for the current resume (file, link, or pasted text). Fill `master-resume.md` from it, section by section, and ask the user to confirm each. Ask for missing numbers on strong bullets; never invent them.
2. Ask: "Any skills recruiters ask for that you don't have?" Write them under "Not experienced".
3. Ask for older tailored resumes (optional). Put only bullets with new facts or angles in `resume-bullets.md`; anything that conflicts with the master goes under "Verify before use".
4. Ask for the file name pattern and page limit (defaults in the template).

## Source of truth

- Read `user/master-resume.md`. It is the primary source for facts about the candidate.
- `user/resume-bullets.md` holds reserve bullets. Use one only when the master has no bullet, or only a weak one, for a `must` keyword or key responsibility. Follow that file's "When to use" rules. Its "Verify before use" items need the user's confirmation first.
- Skills in the master's "Skills inventory" are confirmed and can be used freely wherever the job asks for them.
- A skill, tool, or claim that is in neither file can be used only after the user confirms it in this session (see Step 3).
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

## Step 3 — Confirm gaps with the user

Aim for 100% of `must` keywords. Before writing, ask the user in one batched message about everything that blocks a full match:

- Each `missing` or `adjacent` keyword, `must` first, then `nice`: "Have you used [X]? If yes, where and how (role, what you built, any number)?"
- Each relevant "Verify before use" item from `resume-bullets.md`: "Is this accurate?"
- Each strong bullet that lacks a metric: "Do you have a number for this?"
- Any other information the job requires that is not on file (e.g. years with a specific tool, timezone overlap, a domain such as fintech).

Use a multiple-choice question tool if available (e.g. Yes / No / Partly, with room to add details). Otherwise ask in a short numbered list. Keep each question to one line.

- Confirmed with details → mark `covered` and write the bullet from the user's own words.
- Confirmed without details → add it to Skills only, never to a bullet.
- Denied or unanswered → stays `missing`. Never add it.
- After delivery, list the confirmed facts and suggest adding them to `master-resume.md`.

Fit gate (after the answers): if fewer than half the `must` keywords are covered, stop. Report the gaps in a few lines and ask whether to continue anyway.

## Step 4 — ATS match rules

- Use the job's exact spelling for every covered keyword (`Node.js`, not `Node`; `PostgreSQL`, not `Postgres`, if that's what the job says).
- Write the acronym and the full term once each for key terms (e.g. "Continuous Integration (CI/CD)", "Role-Based Access Control (RBAC)").
- Place every covered `must` keyword in at least one experience bullet, not only in Skills. Put the top 3–5 in the summary too.
- Headline: match the job title when the master supports it (e.g. "Senior Backend Engineer | [core stack]"). Never claim a seniority the master can't support.
- Target: 100% of covered `must` keywords placed in the resume, and every `must` keyword covered unless the user denied it. Keyword stuffing is forbidden: no keyword lists inside bullets, no hidden text, no repeating a term more than 3 times.
- Never add a `missing` keyword to satisfy the ATS.

## Step 5 — Select content

- Header: from the profile: name, headline, location (`city, country · Remote`), email, phone (if set), LinkedIn, GitHub, portfolio (if set).
- Summary: 2–3 lines. Years of experience, the role's core stack, and 1–2 proof points with numbers. No adjectives about personality.
- Skills: 4–6 grouped lines. Order the groups and the items in each group by job relevance. Drop items the job doesn't care about.
- Experience: reverse chronological, 3–4 bullets per role (the oldest role may drop to 2 to fit the page limit). Rank bullets by job relevance, then by impact. Show ownership: the problem, the decision, the result, not a feature list.
- Projects: include projects or open source only if they cover a `must` keyword that experience doesn't, or the role is SaaS/security focused. Maximum 2 bullets.
- Education & Certifications: always one line each.

## Step 6 — Write bullets (Google XYZ formula)

- Shape: "Accomplished [X] as measured by [Y], by doing [Z]." Lead with the result, then the method.
  - Good: "Cut checkout API latency from ~900ms to ~200ms by adding composite indexes after EXPLAIN analysis."
  - Bad: "Responsible for optimizing database queries using indexes."
- Y must be a real metric from the master. Prefer business impact: revenue, orders, users, throughput, latency, cost, time saved, incidents, security risk removed.
- Where no metric exists, state a concrete outcome ("prevented cross-tenant data access") instead of a vague one.
- One idea per bullet. 1–2 lines each. Every bullet starts with a different strong past-tense verb (Cut, Built, Increased, Prevented, Moved, Integrated, Fixed, Designed, Mentored).
- Write for a recruiter first: what changed for the business, then the tech that did it.

## Step 7 — Human tone (no AI signs)

- Banned words and phrases: spearheaded, leveraged, utilized, robust, seamless, cutting-edge, state-of-the-art, innovative, passionate, results-driven, dynamic, synergy, delve, tapestry, landscape, realm, pivotal, meticulous, holistic, empower, elevate, foster, streamline (unless the job uses it), "in today's fast-paced", "proven track record", "responsible for", "helped to".
- No em dashes in bullets or summary. Use commas or periods.
- No triplets of adjectives, no rhetorical framing, no "not only ... but also".
- Vary bullet length and rhythm. Plain words a senior engineer would say out loud.
- No first-person pronouns. No exclamation marks.

## Step 8 — Format (ATS-safe, clean)

- Style: FlowCV "Classic Pure" look (https://flowcv.com/resume-template/classic-pure). Single column, ATS-friendly. No tables, text boxes, columns, icons, images, graphs, or skill bars.
- Standard section headings, in this order: Summary, Technical Skills, Professional Experience, Projects (optional), Education & Certifications.
- Font: Calibri, Arial, or Helvetica. Body 10–10.5 pt, section headings 12–13 pt, name 18–20 pt. Margins 0.5–0.75 in. Plain round bullets. Consistent spacing and alignment.
- Bold the key technologies and results in bullets, sparingly (1–2 phrases per bullet).
- Dates as `Mon YYYY – Mon YYYY` on the same line as the role. Titles and dates must match the master exactly.
- Contact details in the body, not the document header/footer.
- Email, LinkedIn, GitHub, and project links are clickable, with the link text visible (e.g. linkedin.com/in/your-handle).
- No words broken across line endings.

## Step 9 — Build files

- Build a `.docx` (use the docx skill if available), then convert to a text-based PDF (e.g. `soffice --headless --convert-to pdf`).
- File names: `file_name` with `{Name}` (name with underscores) and `{Company}` filled in, as `.docx` and `.pdf`.
- If the user asks for Google Docs, create it there instead and export the PDF.

## Step 10 — Quality checks (do all before delivering)

1. **Page limit:** check the PDF page count against `max_pages` (e.g. `pdfinfo`). If over, cut the lowest-ranked bullet or skill item and rebuild. Never go below 10 pt body or 0.5 in margins to fit.
2. **ATS parse:** extract PDF text (e.g. `pdftotext -layout`). Confirm reading order is correct, headings are present, links work, and no characters are garbled.
3. **Keyword coverage:** every covered `must` keyword appears in the extracted text. Any covered keyword left out → revise.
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
- Confirmed this session: [facts the user confirmed, to add to master-resume.md, or "None"]
- Changes:
  - [what was added, reordered, or cut — 3–5 short lines]
- Ask: [any metric or fact needed to strengthen a bullet, or omit this line]
```

Then ask: "Log this in the job tracker?" If yes, run `/job-tracker add` with this job, passing the ATS match as Match Score %, the Missing list as Gaps, and the PDF for Resume Version.

## Rules

- Never fabricate experience, metrics, or keywords.
- Never exceed `max_pages`.
- Never deliver without running all Step 10 checks.
- Keep chat output to the format above. No long explanations.
