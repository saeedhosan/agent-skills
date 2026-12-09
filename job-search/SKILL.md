---
name: job-search
description: Find open, eligible full-time backend and full-stack jobs across remote job APIs, company ATS boards, LinkedIn and other portals, filter them against the user's resume and job tracker, and hand picks to /job-apply. Use when the user runs /job-search or asks to find jobs.
metadata:
  version: "1.0.0"
---

# Job Search

Find a short list of real, open jobs the user can apply to today. Prefer 5 strong matches over 30 weak ones.

## Usage

- `/job-search` — default roles and locations, all sources
- `/job-search [role] [location]` — e.g. `/job-search laravel developer remote`
- `/job-search source [name]` — one source only: `himalayas`, `remoteok`, `jobicy`, `remotive`, `wwr`, `ats`, `linkedin`, `wellfound`, `local`, `hn`, `yc`
- `/job-search companies` — only the boards in `user/target-companies.md`
- `/job-search more` — next batch, skipping everything already shown this session

## Data

Paths are relative to this skill's folder. If a file is missing, stop and tell the user to run `/job-setup setup job-search`.

- `../job-setup/user/profile.yaml` — `country`, `timezone`, `roles`, `employment`, `work_modes`, `remote_regions`, `onsite_cities`, `no_degree`, `exclude`
- `user/config.yaml` — `keywords`, `seniority`, `local_boards`, `posted_within_days`, `max_results`, `exclude_titles`
- `user/target-companies.md` — company job boards (optional)
- `../job-apply/user/master-resume.md` — for the fit check
- `../job-tracker/user/config.yaml` — `sheet_id`, `tab` to skip tracked jobs (optional; without it, ask the user to paste their tracked job links or skip the check)

Command arguments override these for one run only.

## Setup

Files: `user/config.yaml`, `user/target-companies.md` (templates in `templates/`).

1. Ask for core keywords, seniority, and local job boards for the user's country (offer defaults).
2. Ask for target companies (optional: names, careers URLs, or a file). For each, try the Ashby, Lever, and Greenhouse endpoints with the likely slug; if none respond, use the careers URL as `page`; if no careers page is found, mark `unconfirmed`. Never write a slug that didn't respond.

## Sources

Run them in this order. Fast, structured sources first; browser sources last.

### 1. Public APIs (no login)

| Source | Endpoint | Notes |
|---|---|---|
| Himalayas | `https://himalayas.app/jobs/api/search?q=[keyword]&employment_type=Full Time&sort=recent&page=1` | Use `locationRestrictions` (empty = worldwide) and `timezoneRestrictions`. Link with `applicationLink` and credit Himalayas. Data refreshes daily. |
| Remote OK | `https://remoteok.com/api` | Filter by tags and position locally. First item is metadata; skip it. Credit Remote OK. |
| Jobicy | `https://jobicy.com/api/v2/remote-jobs?count=50&tag=[keyword]` | Check `jobGeo` for region. |
| Remotive | `https://remotive.com/api/remote-jobs?category=software-dev` | Small feed, 24-hour delay. Filter by keyword locally. |
| We Work Remotely | `https://weworkremotely.com/categories/remote-back-end-programming-jobs.rss` and `.../remote-full-stack-programming-jobs.rss` | RSS. Region is in the title or `region` field. |

Fetch order for each endpoint: curl in the shell (works in local agents like Claude Code and Codex), then WebFetch, then open the URL in the browser and read the JSON. Himalayas blocks WebFetch, so use curl or the browser; if a Himalayas MCP server (`himalayas.app/mcp`) is connected, use it instead. If every method fails, skip the source and say so.

### 2. Company ATS boards

Check each company in `user/target-companies.md` (skip this source if the file is missing):

| ATS | Endpoint |
|---|---|
| Ashby | `https://api.ashbyhq.com/posting-api/job-board/[slug]?includeCompensation=true` |
| Lever | `https://api.lever.co/v0/postings/[slug]?mode=json` |
| Greenhouse | `https://boards-api.greenhouse.io/v1/boards/[slug]/jobs?content=true` |

Rows typed `page` have no public job API: read the careers URL and follow links to individual postings. Rows typed `unconfirmed` get one web search for an official careers page; skip them if none turns up. Details are in the reference file.

Keep only titles matching the profile `roles`. Postings returned by the ATS APIs are the employer's own and count as verified open.

### 3. Browser sources (use the user's signed-in browser)

- **LinkedIn Jobs:** `https://www.linkedin.com/jobs/search/?keywords=[role]&f_WT=2&f_TPR=r604800&f_JT=F` (remote, past week, full-time). Read the result list, then open only promising postings. For onsite, use `location=[city]` for each of profile `onsite_cities` and drop `f_WT`.
- **Wellfound:** search the role with remote filter; skip if not signed in.
- **Local boards:** for each board in `local_boards` (e.g. bdjobs), search the role in each of profile `onsite_cities`.

Read pages at a human pace. Don't open more than ~20 postings per source per run.

### 4. Web search

- **Hacker News Who is Hiring:** search for this month's thread, then scan for `REMOTE` and the keywords.
- **YC Work at a Startup:** search `site:workatastartup.com [role] remote`.

## Pipeline

1. **Collect:** gather company, title, location text, employment type, posted date, salary (if published), and link from each source.
2. **Clean links:** strip tracking parameters. LinkedIn → `https://www.linkedin.com/jobs/view/[id]/`.
3. **Dedupe:** merge the same job across sources (same company + similar title). Keep the employer or ATS link when one exists, otherwise the board link.
4. **Skip known jobs:** read the tracker's Company, Role, and Job Link columns. Skip any job already there, and note how many were skipped.
5. **Filter:** apply profile `employment`, `exclude`, `no_degree`, and config `posted_within_days`, `seniority`, `exclude_titles`. A missing posted date is allowed but listed last.
6. **Eligibility (Location Rule):**
   - `Confirmed`: a region in profile `remote_regions` named (worldwide counts), or onsite in one of profile `onsite_cities`.
   - `Unclear`: remote with no region stated. Keep it.
   - `Not eligible`: the text explicitly limits applicants to regions that exclude profile `country` (`US only`, `must reside in EU`, `UK right to work`, a required timezone overlap that rules out profile `timezone`). Drop it.
   - A location shown only in a job card header (e.g. `Poland (Remote)`) is not a restriction.
7. **Fit:** read the master resume. List the posting's must-haves and check each against explicit resume evidence. Keep a job only if at least half are covered.
8. **Verify open:** before showing a job, open its link (or the ATS/single-job endpoint) and confirm it still accepts applications. Drop closed or unreachable postings.
9. **Rank:** `Confirmed` before `Unclear`, then more must-haves covered, then newest. Return at most `max_results`.

## Output

Use this format. Nothing else before it.

```md
## Job Search — [roles] · [locations]

[N] found · [N] after filters · [N] already in tracker · [N] shown
Sources: [source (count), ...] · Skipped: [source — reason]

1. **[Company] — [Job title]**
   - Eligibility: [Confirmed / Unclear] — [region as stated]
   - Fit: [X of Y] must-haves · Gaps: [missing must-haves or "None"]
   - Salary: [as published / Not stated] · Posted: [YYYY-MM-DD / Not stated]
   - Link: [URL] (via [source])
```

After the list, ask: "Which ones should I run /job-apply on, or save to the tracker?"

- `apply [numbers]` → run `/job-apply` on each, one at a time.
- `save [numbers]` → run `/job-tracker add` with Status `saved`.

If nothing passes, say exactly: `No open, eligible matches found for this search.` and list which sources were checked.

## Rules

- Every fact about a job (title, location, salary, date, requirements) comes from the posting or API response. Use `Not stated` when absent. Never guess.
- Never show a job without the open check in Pipeline step 8.
- Never apply, message, or save to the tracker without the user's go-ahead.
- No match percentages or hiring-chance estimates; report must-haves covered as `X of Y`.
- Link to the original posting and name the source. Don't republish listings anywhere else.
- Keep output to the format above.
