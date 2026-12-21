---
name: job-apply
description: Tailor the user's resume to one job posting as a clean, 1-page, ATS-optimized resume with XYZ-formula impact bullets and a human tone. Use when the user runs /job-apply with a job URL, pasted job description, or browser tab, or asks to tailor their resume for a specific job.
metadata:
    version: "1.2.1"
---

# Job Apply

Turn the master resume into a 1-page resume tailored to one job. It must score as a strong ATS match, read well to a recruiter in a 10-second scan, and sound like a person wrote it.

## Usage

- `/job-apply [job URL]`
- `/job-apply [pasted job description]`
- `/job-apply` or `/job-apply tab` — use the job open in the current browser tab
- `/job-apply editable` — make the latest generated resume editable in the browser (see Editing)

## Source of truth

- Read `references/master-resume.md` (relative to this skill folder). It is the primary source for facts about the candidate.
- `references/resume-bullets.md` holds reserve bullets. Use one only when the master has no bullet, or only a weak one, for a `must` keyword or key responsibility. Follow that file's "When to use" rules. Its "Verify before use" items need the user's confirmation first.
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
- `.` or no argument right after `/job-match` → use the job from that match.

## Step 1b — Check the tracker

- Run `/job-tracker check` with the company, job title, and link. Skip this if `/job-match` already ran the check for this job in this session.
- `Same job` found → stop before Step 2. Show the row and ask: skip, follow up instead, or tailor anyway.
- `Same company, other job` → continue, and mention the other row under `Changes` in the output.
- Tracker unreachable → continue, and say so in the output.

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
- Headline: match the job title when the master supports it (e.g. "Senior Backend Engineer | Laravel, Node.js"). Never claim a seniority the master can't support.
- Target: 100% of covered `must` keywords placed in the resume, and every `must` keyword covered unless the user denied it. Keyword stuffing is forbidden: no keyword lists inside bullets, no hidden text, no repeating a term more than 3 times.
- Never add a `missing` keyword to satisfy the ATS.

## Step 5 — Select content

- Header: name, headline, location (Dhaka, Bangladesh · Remote), email, phone, LinkedIn, GitHub.
- Summary: 2–3 lines. Years of experience, the role's core stack, and 1–2 proof points with numbers. No adjectives about personality.
- Skills: 4–6 grouped lines. Order the groups and the items in each group by job relevance. Drop items the job doesn't care about.
- Experience: reverse chronological, 3–4 bullets per role (Fiverr may drop to 2 to fit one page). Rank bullets by job relevance, then by impact. Show ownership: the problem, the decision, the result, not a feature list.
- Projects: include Sendocs or open source only if they cover a `must` keyword that experience doesn't, or the role is SaaS/security focused. Maximum 2 bullets.
- Education & Certifications: always one line each.

## Step 6 — Write bullets (Google XYZ formula)

- Shape: "Accomplished [X] as measured by [Y], by doing [Z]." Lead with the result, then the method.
    - Good: "Cut AI campaign query time from ~850ms to ~150ms by adding composite indexes after EXPLAIN analysis."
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

- Style: FlowCV "Classic Pure" (https://flowcv.com/resume-template/classic-pure), reproduced by `assets/resume-template.html`. Single column, ATS-friendly. No tables, text boxes, columns, icons, images, graphs, or skill bars.
- Standard section headings, in this order: Summary, Technical Skills, Professional Experience, Projects (optional), Education & Certifications.
- Font: IBM Plex Sans (bundled in `assets/fonts/`). Body 10–10.5 pt, section headings 12–13 pt, name 18–20 pt, headline 15 pt. Classic Pure margins (0.55 in sides). Plain round bullets. Consistent spacing and alignment.
- Pages: 1 by default. Maximum 2, only when the user asks for 2.
- Bold the key technologies and results in bullets, sparingly (1–2 phrases per bullet).
- Entry line: **Title,** Company on the left; `Mon YYYY – Mon YYYY | Type (Country)` on the right. Titles and dates must match the master exactly.
- Contact details in the body, not the document header/footer.
- Email, LinkedIn, GitHub, and project links are clickable, with the link text visible (linkedin.com/in/saeedhosan).
- No words broken across line endings, and no line that ends on a single leftover word.
- Fill the page: no large blank space at the bottom.

## Step 9 — Build the PDF

Build the resume as HTML and render it straight to PDF with headless Chromium. Don't make a DOCX: converting it changes fonts and line breaks.

1. Copy `assets/resume-template.html` (next to this file) to the working folder as `[file name].html`. Fill it with the selected content, repeating the `.entry`, `li`, and skills `p` blocks as needed. Keep the structure and classes; change `:root` values only for page size or to stay within the size limits.
2. Page size: Letter by default; A4 if the job is in a country that uses A4 and the user hasn't said otherwise. For A4, set `--page-width: 210mm`, `--page-height: 297mm`, and `@page { size: 210mm 297mm; }`.
3. Render and fit:

    ```bash
    node scripts/render.mjs [file name].html [file name].pdf --fit
    ```

    For 2 pages add `--max-pages 2`. `--fit` starts from Classic Pure spacing and adjusts section spacing, then line height, then body size (up to 10.5 pt) so the content fills 96–99.5% of the last page. It writes the values back into the HTML and prints a JSON report. The script loads the bundled fonts itself, so the HTML can live in any folder. It needs Playwright (`npm i -D playwright && npx playwright install chromium`); it falls back to a system Chrome.

4. Act on the report and re-run until `status` is `ok` and `singleWordLines` is empty:
    - `too-wide` → shorten the lines in `tooWide` (e.g. show `LinkedIn` instead of the full URL as the link text). Otherwise Chrome shrinks the whole PDF to fit.
    - `overflow` → cut the lowest-ranked bullet or skill item.
    - `underfill` → add the next most relevant bullet (master, then reserve) or a skills line. Never pad with filler.
    - `singleWordLines` → reword those lines (shorter or longer) so the last line has at least two words.
    - `fonts` must show `IBM Plex Sans`. Anything else means the bundled fonts didn't load; check that `assets/fonts/` exists and re-run.
5. File name: `Saeed_Hosan_<Job_Title>_Resume.pdf`. Keep the HTML next to it so later edits re-render the same way.

If there is no shell or Node.js, write the HTML file, copy `assets/fonts/` next to it as `fonts/`, and tell the user to open it in Chrome and print it (Destination "Save as PDF", Margins "Default", Headers and footers off).

## Editing

The HTML next to the PDF is the editable source. Never edit the PDF.

- **User asks for a change** ("reword the second Bright bullet", "add Kubernetes"): edit the HTML, keep every claim true to the master and reserve files (Step 3 rules apply to new skills), re-run `render.mjs --fit`, fix what the report flags, and deliver the new PDF.
- **`/job-apply editable`:** only on this command, never by default.
    1. Take the latest resume generated in this session; if none, the newest `*_Resume.html` in the working folder. Name it in one line.
    2. Insert the contents of `assets/editable.html` right before `</body>` (skip if a `.toolbar` is already there). Make sure `fonts/` sits next to the HTML (`render.mjs` copies it; otherwise copy `assets/fonts/`).
    3. Tell the user: open the `.html` in Chrome and click any text to edit; click **Save as PDF** (Destination "Save as PDF", Margins "Default", Headers and footers off); click **Download HTML** to keep the edited source and replace the old `.html` with it.
    4. Browser edits skip the layout checks. If the user changed more than a few words, offer to re-run `render.mjs --fit` on the downloaded HTML.

## Step 10 — Quality checks (do all before delivering)

1. **Layout:** the render report shows the target page count, `status: ok`, `fonts: ["IBM Plex Sans"]`, and no `singleWordLines`. Never go below 10 pt body or change margins to fit.
2. **ATS parse:** extract the PDF text (e.g. `pdftotext -layout`, or read the PDF). Confirm reading order is correct, headings are present, links work, and no characters are garbled.
3. **Keyword coverage:** every covered `must` keyword appears in the extracted text. Any covered keyword left out → revise.
4. **Tone scan:** search the text for every banned word and em dash. Fix any hit.
5. **Truth check:** every bullet maps to a master or reserve line. Remove anything that doesn't, and any "Verify before use" item the user hasn't confirmed.
6. **Recruiter scan:** the top third of the page alone should show title match, years, core stack, and one strong number.

## Output

Deliver the PDF, then only this:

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

Then ask: "Log this in the job tracker?" If yes, run `/job-tracker add` (which updates the existing row if the check found the same job) with this job, passing the ATS match as Match Score %, the Missing list as Gaps, and the PDF for Resume Version.

## Rules

- Never fabricate experience, metrics, or keywords.
- Never exceed the page limit (1 by default, 2 only when asked) or leave the last page visibly underfilled.
- Never deliver without running all Step 10 checks.
- Keep chat output to the format above. No long explanations.
