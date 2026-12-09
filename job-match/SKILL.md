---
name: job-match
description: Match one job (URL, pasted job description, or current browser tab) against the user's resume with a minimal verdict, or triage a whole job list with `all` into an apply/skip table.
---

# Job Match

## Usage

- `/job-match [job URL]` — fetch and match that posting
- `/job-match [pasted job description]` — match the pasted text
- `/job-match` or `/job-match tab` — match the job open in the current browser tab
- `/job-match all` — triage the job list open in the current browser tab
- `/job-match all [list URL]` — triage a job list page
- `/job-match all [pasted content]` — triage pasted content with many jobs
- Optional: `resume: [profile]` — a key in `resume.profiles` (default `resume.default_profile`)

## Routing

- First word is `all` → follow the Location Rule and **All Mode** at the end of this file only. Skip Steps 1–4, Rules and Output.
- Anything else → follow Steps 1–4, Rules and Output. All Mode does not apply.

## Data

Find the job skills data and use the first location that has `config.yaml`:

1. `$JOB_SKILLS_DIR` (environment variable)
2. `~/.job-skills/`
3. Google Drive: the folder titled `job-skills` (search with the Drive connector; read files inside it by name)

File paths in `config.yaml` are relative to that location. Write any updates back to the same location. If no location is found (for example, a web agent without Drive), ask the user to run `/job-setup` or paste `config.yaml`.

Settings used:

- `resume.profiles` and `resume.default_profile` — resume files; `resume.master` if no profiles are set
- `profile.country`, `profile.timezone` — candidate location
- `search.employment`, `search.work_modes`, `search.remote_regions`, `search.onsite_cities`, `search.no_degree`, `search.exclude`, `search.roles`

## Location Rule (both modes)

- A location shown in a job header or card (e.g. `Poland (Remote)`, `Idaho, United States`) is NOT a restriction. Job boards like LinkedIn show the company's or the search's location there.
- Location is restricted only when the job text explicitly says so: `only`, `US Remote`, `must be based in`, `residents of`, `work authorization in`, a required timezone overlap that rules out `profile.timezone`, or a similar explicit limit that excludes `profile.country`.
- No explicit restriction → treat as `Unclear`, never `Not eligible` or `Skip`.

## Step 1 — Detect input

1. Input starts with `http` → URL.
2. Input is longer text → pasted job description.
3. No input or `tab` → current browser tab.

## Step 2 — Get the full job text

- URL: use WebFetch. If blocked or empty (LinkedIn, JS-heavy ATS), open it in the preferred browser and read the page text.
- Tab: use the preferred browser (built-in browser first, then Claude in Chrome). Read the active tab's page text. If the tab is a job list rather than one posting, ask which job.
- Pasted text: use as-is.

## Step 3 — Load the resume

- Read only the selected profile's file from the data location. Do not read other profiles.
- If no profiles are configured, read `resume.master`.
- Never use memory or a summary in place of the resume. If neither source can be read, stop and ask for the resume.

## Step 4 — Analyze

1. Extract eligibility region, employment type, work mode, degree, salary, posting date. Use `Not stated` when absent.
2. Eligibility for the candidate's location:
   - `Confirmed` — a region in `search.remote_regions` named (worldwide counts), or onsite in one of `search.onsite_cities`
   - `Unclear` — remote with no region stated
   - `Not eligible` — explicit restriction excluding `profile.country`, per the Location Rule
   - Header-only locations follow the Location Rule (`Unclear`)
3. List the posting's must-have requirements and check each against explicit resume evidence.
4. Verdict:
   - `Skip` — Not eligible, degree required (when `search.no_degree` is true), employment type not `search.employment`, matches `search.exclude`, or fewer than half the must-haves covered
   - `Apply` — eligibility Confirmed or Unclear and all or all-but-one must-haves covered
   - `Apply after tailoring` — otherwise

## Rules

- Answer everything in the first response. Never defer details to a follow-up.
- Every job fact must come from the job text. Never invent salary, dates, eligibility, or company facts.
- Fit must rest on explicit resume evidence. Never inflate experience.
- No hiring probabilities or match percentages.
- Keep each line short: a few words, no sentences of commentary.

## Output

Use exactly this format. Nothing before or after it. Omit `Gaps` only when every must-have is covered.

```md
## [Company] — [Job title]

Verdict: [Apply / Apply after tailoring / Skip] — [X of Y must-haves]
  - Eligibility: [Confirmed / Unclear / Not eligible] — [region as stated]
  - Employment: [ ]
  - Work mode: [ ]
  - Degree: [ ]
  - Salary: [ ]
  - Posted: [YYYY-MM-DD / Not stated]
- Matches: [covered must-haves, comma-separated]
- Gaps: [missing or partial must-haves, comma-separated]
- Link: [job URL, or "Pasted" / current tab URL]
```

## All Mode

Only for `/job-match all`. Triages job cards from a list; does not change single-job matching.

### A1 — Get the list

- No argument → read the active browser tab's page text (preferred browser first). If it is a single posting, not a list, treat it as one card.
- URL → WebFetch; if blocked or empty, open it in the preferred browser and read the page text.
- Pasted content → use as-is.

### A2 — Extract cards

- Split into one card per job. Extract company, job title, location, employment hints (contract, freelance, part-time), and job link.
- Use only what each card shows. Link is `Not stated` when the card has none.
- Remove duplicates (same link, or same company + title).
- Do not open individual postings and do not load the resume.

### A3 — Verdict per card

- Apply the Location Rule to each card. Never skip on the card's location alone.
- `Skip` — explicit location restriction excluding `profile.country`, employment type other than `search.employment`, matches `search.exclude`, or title outside `search.roles` / `search.keywords`
- `Apply` — everything else whose title fits `search.roles`
- Apply means open it next with `/job-match [link]` for the full match.

### A4 — Output

Use exactly this format. Nothing before or after it. Apply rows first, then Skip. Reason is a few words.

```md
## Results

[N] discovered, [N] apply, [N] skip

| Company | Job title | Verdict | Reason | Link |
| ------- | --------- | ------- | ------ | ---- |
| [ ]     | [ ]       | [Apply / Skip] | [ ] | [URL / Not stated] |
```

If no job cards are found, say exactly: `No job listings found.`
