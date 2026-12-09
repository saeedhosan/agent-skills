---
name: job-search
description: Find open, eligible full-time backend and full-stack jobs across remote job APIs, company ATS boards, LinkedIn and other portals, filter them against the user's resume and job tracker, and hand picks to /job-apply. Use when the user runs /job-search or asks to find jobs.
---

# Job Search

Find a short list of real, open jobs the user can apply to today. Prefer 5 strong matches over 30 weak ones.

## Usage

- `/job-search` — default roles and locations, all sources
- `/job-search [role] [location]` — e.g. `/job-search laravel developer remote`
- `/job-search source [name]` — one source only: `himalayas`, `remoteok`, `jobicy`, `remotive`, `wwr`, `ats`, `linkedin`, `wellfound`, `local`, `hn`, `yc`
- `/job-search companies` — only the boards in the target companies file
- `/job-search more` — next batch, skipping everything already shown this session

## Data

Find the job skills data and use the first location that has `config.yaml`:

1. `$JOB_SKILLS_DIR` (environment variable)
2. `~/.job-skills/`
3. Google Drive: the folder titled `job-skills` (search with the Drive connector; read files inside it by name)

File paths in `config.yaml` are relative to that location. Write any updates back to the same location. If no location is found (for example, a web agent without Drive), ask the user to run `/job-setup` or paste `config.yaml`.

Settings used:

- `search.*` — roles, keywords, seniority, employment, work modes, remote regions, onsite cities, local boards, posted window, max results, degree rule, exclusions
- `profile.country`, `profile.timezone` — for the Location Rule
- `resume.master` — for the fit check
- `tracker.sheet_id`, `tracker.tab` — to skip jobs already tracked
- `companies` — the target companies file

Command arguments override these for one run only.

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

For each company in the `companies` file (`target-companies.md` in the data location). If the file is missing, skip this source.

| ATS | Endpoint |
|---|---|
| Ashby | `https://api.ashbyhq.com/posting-api/job-board/[slug]?includeCompensation=true` |
| Lever | `https://api.lever.co/v0/postings/[slug]?mode=json` |
| Greenhouse | `https://boards-api.greenhouse.io/v1/boards/[slug]/jobs?content=true` |

Rows typed `page` have no public job API: read the careers URL and follow links to individual postings. Rows typed `unconfirmed` get one web search for an official careers page; skip them if none turns up. Details are in the reference file.

Keep only titles matching `search.roles`. Postings returned by the ATS APIs are the employer's own and count as verified open.

### 3. Browser sources (use the user's signed-in browser)

- **LinkedIn Jobs:** `https://www.linkedin.com/jobs/search/?keywords=[role]&f_WT=2&f_TPR=r604800&f_JT=F` (remote, past week, full-time). Read the result list, then open only promising postings. For onsite, use `location=[city]` for each of `search.onsite_cities` and drop `f_WT`.
- **Wellfound:** search the role with remote filter; skip if not signed in.
- **Local boards:** for each board in `search.local_boards` (e.g. bdjobs), search the role in each of `search.onsite_cities`.

Read pages at a human pace. Don't open more than ~20 postings per source per run.

### 4. Web search

- **Hacker News Who is Hiring:** search for this month's thread, then scan for `REMOTE` and the keywords.
- **YC Work at a Startup:** search `site:workatastartup.com [role] remote`.

## Pipeline

1. **Collect:** gather company, title, location text, employment type, posted date, salary (if published), and link from each source.
2. **Clean links:** strip tracking parameters. LinkedIn → `https://www.linkedin.com/jobs/view/[id]/`.
3. **Dedupe:** merge the same job across sources (same company + similar title). Keep the employer or ATS link when one exists, otherwise the board link.
4. **Skip known jobs:** read the tracker's Company, Role, and Job Link columns. Skip any job already there, and note how many were skipped.
5. **Filter:** apply `search.employment`, `search.posted_within_days`, `search.seniority`, `search.exclude`, and `search.no_degree`. A missing posted date is allowed but listed last.
6. **Eligibility (Location Rule):**
   - `Confirmed`: a region in `search.remote_regions` named (worldwide counts), or onsite in one of `search.onsite_cities`.
   - `Unclear`: remote with no region stated. Keep it.
   - `Not eligible`: the text explicitly limits applicants to regions that exclude `profile.country` (`US only`, `must reside in EU`, `UK right to work`, a required timezone overlap that rules out `profile.timezone`). Drop it.
   - A location shown only in a job card header (e.g. `Poland (Remote)`) is not a restriction.
7. **Fit:** read `resume.master`. List the posting's must-haves and check each against explicit resume evidence. Keep a job only if at least half are covered.
8. **Verify open:** before showing a job, open its link (or the ATS/single-job endpoint) and confirm it still accepts applications. Drop closed or unreachable postings.
9. **Rank:** `Confirmed` before `Unclear`, then more must-haves covered, then newest. Return at most `search.max_results`.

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
