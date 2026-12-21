---
name: job-search
description: "Find open, eligible full-time backend and full-stack jobs across remote job APIs, company ATS boards, LinkedIn and other portals, filter them against the user's resume and job tracker sheet. Self-contained: runs without other skills. Use when the user runs /job-search or asks to find jobs."
metadata:
    version: "2.0.1"
---

# Job Search

Find a short list of real, open jobs the user can apply to today. Prefer 5 strong matches over 30 weak ones.

## Usage

- `/job-search` — default roles and locations, all sources
- `/job-search [role] [location]` — e.g. `/job-search laravel developer remote`
- `/job-search [portal]` (or `source [portal]`) — one portal only: `himalayas`, `remoteok`, `jobicy`, `remotive`, `wwr`, `ats`, `linkedin`, `hn`, `wellfound`, `yc`, `bdjobs`, `nextjobz`. Runs `scan.py --portal [portal]`; falls back to the browser when the script can't fetch it (see **Portal fallback**)
- `/job-search companies` — only the boards in `references/target-companies.md`
- `/job-search more` — next batch, skipping everything already shown this session
- `/job-search history` — show counts from the history store (seen, shown, skipped, by month) and stop
- `/job-search fresh` — ignore the history store for this run (still writes to it)
- `/job-search wide` — scan every company board in `scan.boards_file` (Ashby, Greenhouse, Lever, Workable, SmartRecruiters, Recruitee, Personio; about 6 minutes) and refresh the active-boards list; run it about once a week
- `/job-search sync-history` — two-way sync of the history files (shared and local) with one script call, then stop. Add `sheet` to include the backup sheet tab. See **Sync**.

## Configuration

```yaml
roles:
    [
        Backend Engineer,
        Full-Stack Engineer,
        Software Engineer,
        PHP Developer,
        Laravel Developer,
        Node.js Engineer,
    ]
keywords: [Laravel, PHP, Node.js, TypeScript, React]
title_include:
    [
        backend,
        back-end,
        back end,
        full stack,
        full-stack,
        fullstack,
        software engineer,
        software developer,
        php,
        laravel,
        node,
        typescript,
        api engineer,
        platform engineer,
        product engineer,
        web developer,
        web engineer,
    ]
seniority: [Mid-level, Senior]
locations:
    remote: [Worldwide, Anywhere, Global, Asia, Asia Pacific, APAC, South Asia, Bangladesh]
    onsite: [Dhaka]
    timezone_utc_offset: 6
employment: [full-time]
posted_within_days: 14
max_results: 5
experience_years: 5
exclude:
    titles:
        [
            Frontend,
            Front-end,
            Front End,
            Staff,
            Principal,
            Lead,
            Manager,
            Director,
            Head,
            VP,
            Architect,
            Data,
            ML,
            Machine Learning,
            AI Research,
            iOS,
            Android,
            Mobile,
            React Native,
            DevOps,
            SRE,
            Site Reliability,
            QA,
            Test,
            Intern,
            Junior,
            Embedded,
            Firmware,
            Security,
            Salesforce,
            SAP,
            .NET,
            C#,
            Rust,
        ]
    employment: [freelance, contract, contractor, part-time, part time, internship, temporary, temp]
    keywords: [WordPress, Shopify theme, crypto trading]
    companies: [agency, staffing, outsourcing, recruitment, recruiting, talent solutions]
    degree_required: true
resume: references/master-resume.md # own copy, next to this file
tracker:
    sheet: 1qcd8zZsj3K8LrtlHw9cY0mc0nPM5opfmtGYjquglIZw
    tab: Sheet1
history:
    shared_file: /mnt/project-files/job-search/search-history.csv # first choice: project shared folder (works in cloud sessions)
    file: history/seen.jsonl # local only, git-ignored, next to this file
    sheet_tab: Search history # last-resort fallback and old backup, in the tracker sheet above
    repost_after_days: 30
scan:
    feeds: [himalayas, remoteok, jobicy, remotive, wwr, linkedin, hn] # run by script
    browser_portals: [wellfound, yc, bdjobs, nextjobz] # no script source: browser after the scan
    ats: [ashby, greenhouse, lever, workable, smartrecruiters, recruitee, personio] # company-board ATS types to scan
    boards_file: data/boards.tsv # ~27k company boards on the ATS types above (career-ops registry, CC BY 4.0)
    active_boards_file: /mnt/project-files/job-search/active-boards.tsv # boards that had matching titles; written by --boards all
    concurrency: 24
    timeout_seconds: 20
    linkedin_geo_ids: [92000000, 91000003] # LinkedIn guest search regions: Worldwide, APAC
    browser_urls: # opened when a portal's script fetch fails (FALLBACK)
        linkedin:
            - https://www.linkedin.com/jobs/search/?keywords=backend%20engineer&f_WT=2&f_TPR=r604800&f_JT=F&geoId=91000003
            - https://www.linkedin.com/jobs/search/?keywords=full%20stack%20engineer&f_WT=2&f_TPR=r604800&f_JT=F&geoId=91000003
        wellfound:
            - https://wellfound.com/role/r/backend-engineer
            - https://wellfound.com/role/r/full-stack-engineer
            - https://wellfound.com/role/r/software-engineer
            - https://wellfound.com/role/r/php-developer
        himalayas:
            - https://himalayas.app/jobs/backend-engineer
            - https://himalayas.app/jobs/full-stack-engineer
        hn:
            - https://news.ycombinator.com/submitted?id=whoishiring
        yc:
            - https://www.workatastartup.com/jobs?role=eng&remote=only
        bdjobs:
            - https://jobs.bdjobs.com/jobsearch.asp?txtsearch=laravel
        nextjobz:
            - https://nextjobz.com.bd
```

Command arguments override these for one run only.

## Scripts first (zero-token)

Sources 1 and 2 below run in code. Never fetch them by hand when Python 3 is available:

```bash
python3 <skill>/scripts/scan.py                 # feeds + target and active boards (~1 min)
python3 <skill>/scripts/scan.py --boards all    # /job-search wide: all ~27k boards (~6 min)
```

- Settings come from the `## Configuration` block above (roles, `title_include`, `exclude`, `locations`, `employment`, `posted_within_days`, `max_results`, `experience_years`, `scan`). Edit the config, not the scripts.
- It fetches in parallel, cleans links, drops excluded titles, old, contract and region-locked jobs, skips jobs in history (and in the tracker when given `--tracker-dump`), scores the rest against the resume with `match.py`, logs scored jobs to history, and prints one ranked line per job. Full records of every ranked job go to `/tmp/job-search/candidates.jsonl`.
- For the tracker check, save a `get_values` result of the tracker tab's Company, Role and Job Link columns to a temp JSON file and pass `--tracker-dump FILE`; don't print it.
- Treat the script's verdict and must-have count as a first pass. Before showing a job, read its description from `candidates.jsonl` (only that job's line, with `grep -F` on the link) to confirm eligibility, must-haves and gaps. `⚠ region` and `⚠ years` flags need a look; `Check manually` means too few known skills were found to score.
- `python3 <skill>/scripts/match.py --url URL` scores one Ashby, Lever or Greenhouse job; `match.py < jd.txt` scores pasted text.
- `/job-search more` → run the scan again; jobs already shown are now in history, so the next ranked jobs come up.
- A normal `/job-search` is two passes: first the script (all feeds, including LinkedIn guest search and HN, plus the boards); then the browser, only for the portals on the script's `browser next:` line (`browser_portals` plus any feed that failed). For each, follow **Portal fallback** and run `--import`, then merge the ranked results.
- If Python isn't available or the script fails, use the manual steps below.
- After changing the config or the scripts, run the tests in `tests/README.md` (offline in about a second; `JOB_SEARCH_LIVE=1` for a live end-to-end check).

### Portal fallback

`scan.py --portal NAME` exits with code 3 and prints `FALLBACK browser` when the portal can't be fetched by script (network block, error, zero jobs) or has no script source (`wellfound`, `yc`, `bdjobs`). Then:

1. Open the `open:` URLs it prints (from `scan.browser_urls`) in the browser (built-in browser first, the user's Chrome for signed-in sites like Wellfound and LinkedIn). Read the result list as text; don't open every job.
2. Write one JSON line per job card to `/tmp/job-search/import.jsonl`: `{"company", "title", "location", "link", "posted": "YYYY-MM-DD", "employment", "salary"}`. Add `"description"` only for jobs you opened.
    - Keep the export small: build the lines with JavaScript in the page (Wellfound: parse `__NEXT_DATA__`; Apollo `StartupResult` → `highlightedJobListings` → `JobListingSearchResult`, location from `acceptedRemoteLocationNames`), drop cards older than `posted_within_days` there, then put the lines into the page body and read them with one page-text call. Don't paste raw page text.
3. Run `python3 <skill>/scripts/scan.py --import /tmp/job-search/import.jsonl --source NAME`. The same filters, history check, scoring, logging and ranked output apply.
4. Open only the top ranked postings to confirm, as in **Scripts first**.

## Sources

Run them in this order. Fast, structured sources first; browser sources last.

### 1. Public APIs (no login)

| Source           | Endpoint                                                                                                                      | Notes                                                                                                                                              |
| ---------------- | ----------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| Himalayas        | `https://himalayas.app/jobs/api/search?q=[keyword]&employment_type=Full Time&sort=recent&page=1`                              | Use `locationRestrictions` (empty = worldwide) and `timezoneRestrictions`. Link with `applicationLink` and credit Himalayas. Data refreshes daily. |
| Remote OK        | `https://remoteok.com/api`                                                                                                    | Filter by tags and position locally. First item is metadata; skip it. Credit Remote OK.                                                            |
| Jobicy           | `https://jobicy.com/api/v2/remote-jobs?count=50&tag=[keyword]`                                                                | Check `jobGeo` for region.                                                                                                                         |
| Remotive         | `https://remotive.com/api/remote-jobs?category=software-dev`                                                                  | Small feed, 24-hour delay. Filter by keyword locally.                                                                                              |
| We Work Remotely | `https://weworkremotely.com/categories/remote-back-end-programming-jobs.rss` and `.../remote-full-stack-programming-jobs.rss` | RSS. Region is in the title or `region` field.                                                                                                     |

Fetch order for each endpoint: curl in the shell (works in local agents like Claude Code and Codex), then WebFetch, then open the URL in the browser and read the JSON. Himalayas blocks WebFetch, so use curl or the browser; if a Himalayas MCP server (`himalayas.app/mcp`) is connected, use it instead. If every method fails, skip the source and say so.

### 2. Company ATS boards

For each company in `references/target-companies.md`:

| ATS        | Endpoint                                                                        |
| ---------- | ------------------------------------------------------------------------------- |
| Ashby      | `https://api.ashbyhq.com/posting-api/job-board/[slug]?includeCompensation=true` |
| Lever      | `https://api.lever.co/v0/postings/[slug]?mode=json`                             |
| Greenhouse | `https://boards-api.greenhouse.io/v1/boards/[slug]/jobs?content=true`           |

Rows typed `page` have no public job API: read the careers URL and follow links to individual postings. Rows typed `unconfirmed` get one web search for an official careers page; skip them if none turns up. Details are in the reference file.

Keep only titles matching `roles`. Postings returned by the ATS APIs are the employer's own and count as verified open.

### 3. Browser sources (use the user's signed-in browser)

- **LinkedIn Jobs:** `https://www.linkedin.com/jobs/search/?keywords=[role]&f_WT=2&f_TPR=r604800&f_JT=F` (remote, past week, full-time). Read the result list, then open only promising postings. For onsite, use `location=Dhaka` and drop `f_WT`.
- **Wellfound:** search the role with remote filter; skip if not signed in.
- **bdjobs:** search the role for Dhaka (onsite only).

Read pages at a human pace. Don't open more than ~20 postings per source per run.

### 4. Web search

- **Hacker News Who is Hiring:** search for this month's thread, then scan for `REMOTE` and the keywords.
- **YC Work at a Startup:** search `site:workatastartup.com [role] remote`.

## Pipeline

1. **Collect:** gather company, title, location text, employment type, posted date, salary (if published), and link from each source.
2. **Clean links:** strip tracking parameters. LinkedIn → `https://www.linkedin.com/jobs/view/[id]/`.
3. **Dedupe:** merge the same job across sources (same company + similar title). Keep the employer or ATS link when one exists, otherwise the board link.
4. **Skip known jobs:**
    - Tracker: read the tracker's Company, Role, and Job Link columns. Skip any job already there, and note how many were skipped.
    - History: check the history store (see **History**) with a search per job, never by loading the whole store. Skip any job whose `link` matches, or whose `company` + `role` match, an entry with `status` `shown`, `skipped`, or `expired` — unless `fresh` was passed. Note how many were skipped.
5. **Filter:** apply `employment`, `posted_within_days`, `seniority`, and `exclude`. A missing posted date is allowed but listed last.
6. **Eligibility (Location Rule):**
    - `Confirmed`: worldwide, Asia, APAC, or Bangladesh named, or Dhaka onsite.
    - `Unclear`: remote with no region stated. Keep it.
    - `Not eligible`: the text explicitly limits applicants to regions that exclude Bangladesh (`US only`, `must reside in EU`, `UK right to work`, a required timezone overlap that rules out UTC+6). Drop it.
    - A location shown only in a job card header (e.g. `Poland (Remote)`) is not a restriction.
7. **Open once (fit + open check):** read the resume file once per run. Order the remaining jobs by `Confirmed` before `Unclear`, then newest. Open each job's link (or the ATS/single-job endpoint) a single time and, from that one read:
    - confirm it still accepts applications; drop closed or unreachable postings.
    - list the posting's must-haves and check each against explicit resume evidence. Keep it only if at least half are covered. Verdict: `Apply` if all or all but one are covered; otherwise `Apply after tailoring`.
    - Stop opening postings once `max_results` jobs have passed. Unopened jobs stay unrecorded so `/job-search more` picks them up next.
8. **Structured data first:** when an API or ATS response already includes the full description and open status, use it and don't open the page.
9. **Rank:** `Apply` before `Apply after tailoring`, then `Confirmed` before `Unclear`, then more must-haves covered, then newest. Return at most `max_results`.
10. **Flags:** add a `⚠` line to a shown job when:
    - its company + role is in history with `first_seen` more than `repost_after_days` ago (a link match was already skipped in step 4, so this catches the same job re-listed under a new link): `⚠ First seen [YYYY-MM-DD], possibly reposted`.
    - it has no posted date: `⚠ No posted date`.
      Flags never drop a job.
11. **Record:** append every job that reached step 4 to the history store: `shown` for jobs in the output, `skipped` for jobs dropped by filters, eligibility, or fit (with a short `reason`), `expired` for jobs that failed the open check. Don't record jobs skipped as already known.

## History

A log of every job the skill has looked at, so later runs don't show or re-check the same jobs.

- Store: pick one per run, before Pipeline step 4, in this order:
    - Shared file: `history.shared_file`. Use it whenever that path exists and can be written (Claude projects mount the shared folder at `/mnt/project-files/`; on a network mount, write the path with a trailing slash on the folder and never search the whole folder). It is CSV with header `link,company,role,source,first_seen,status,reason`, one job per line, `link` first, fields quoted when they contain a comma.
    - Local file: `history.file`, relative to this skill folder. Use it only when the skill runs from a folder on the user's own computer (a local checkout used by Claude Code, Codex or similar) and the file can be read and written. Create the `history/` folder if it is missing. It is listed in this skill's `.gitignore` and never committed.
    - Google Sheet fallback: tab `history.sheet_tab` in `tracker.sheet`. Use it only when neither file can be used (for example a synced or read-only skill folder under `~/.claude/skills/synced/` with no shared folder). When a file store is in use, don't read or write this tab; it stays as a backup of older entries.
- For the shared file, always use `scripts/history.py` in this skill's folder (Python 3 standard library; give its full path). `$FILE` below is `history.shared_file`. It reads the file itself, so the store never enters the context:
    - Check: after Pipeline step 3, send every candidate in one call, one per line as `link<TAB>company<TAB>role`:
      `python3 scripts/history.py check "$FILE" --repost-days 30 <<'EOF'` … `EOF`
      It prints one line per job in the same order: `NEW`, `SEEN` (skip it) or `REPOST` (same company + role under a new link, first seen more than `repost_after_days` ago: keep it with the Pipeline step 10 flag). It matches links after removing tracking params (LinkedIn by job id, `gh_jid` and similar kept), then company + role ignoring legal suffixes, punctuation and seniority words.
    - Add: at the end of the run, one call with every job that reached step 4, one per line as `link<TAB>company<TAB>role<TAB>source<TAB>status<TAB>reason`:
      `python3 scripts/history.py add "$FILE" <<'EOF'` … `EOF`
      It stamps today's date, skips a job already logged with the same status, appends in one write and checks the write. Keep tabs out of the fields.
    - Stats: `python3 scripts/history.py stats "$FILE"` for `/job-search history`.
    - If Python isn't available, fall back to `grep -F -i -m1` on the link or job id per candidate and append CSV lines with `cat >>`. Never read the file whole, and never rewrite, reorder or delete its lines.
- Still check the tracker (`tracker.tab`) for jobs already applied to or saved, as in Pipeline step 4; the history store does not replace it.
- Sheet tab layout: row 1 headers `company`, `role`, `link`, `source`, `first_seen`, `status`, `reason`, one job per row. If the tab is missing, create it with those headers (adding this tab is allowed; never touch the tracker tab's columns). Read the whole tab once per run; append all new rows in one write at the end of the run.
- Name the store used in the counts line: `History: shared`, `History: local`, `History: sheet`, or `History: unavailable`.
- Local file format: JSON Lines, one object per job, appended only:
  `{"company": "", "role": "", "link": "", "source": "", "first_seen": "YYYY-MM-DD", "status": "shown|skipped|expired", "reason": ""}`
- Links are the cleaned links from Pipeline step 2. Compare company and role case-insensitively, ignoring punctuation and legal suffixes (Inc, Ltd, GmbH).
- When a job is already in the file, keep its first `first_seen`; append a new line only if its status changes.
- In the sheet, the same rules apply: keep the first `first_seen`; add a row only for a new job or a changed status.
- If no store can be read or written, run the search without history and add `History: unavailable` to the counts line. Never fail the search because of history.
- Never put resume content, salaries, or personal data in the history file or tab.

## Sync

`/job-search sync-history` makes the file stores hold the same jobs with one script call and no file content in the context. It is append-only: nothing is edited, reordered or deleted.

- Default: run one command with every file store you can reach (leave out the local file unless you run from a writable local checkout):
  `python3 scripts/history.py sync "<history.shared_file>" "<history.file>"`
  Reply with the script's summary lines only, for example `shared +3 · local +120 · 330 unique`.
- The sheet tab is a frozen backup and is not synced by default. Only if the user asks for `/job-search sync-history sheet`: read the tab once with `get_values` (`'<sheet_tab>'!A1:G`), save the raw JSON to `/tmp/history-sheet.json` without printing it, add `--sheet-dump /tmp/history-sheet.json --sheet-out /tmp/history-sheet-add.json` to the command, then append the `--sheet-out` rows to the tab with one `append_values` call (`valueInputOption: RAW`). Never touch the tracker tab. This costs tokens because the whole tab is read.

## Output

Use this format. Nothing else before it.

```md
## Job Search — [roles] · [locations]

[N] found · [N] after filters · [N] already in tracker · [N] seen before · [N] shown
Sources: [source (count), ...] · Skipped: [source — reason]

1. **[Company] — [Job title]**
    - Verdict: [Apply / Apply after tailoring] — [X of Y] must-haves · Gaps: [missing must-haves or "None"]
    - Eligibility: [Confirmed / Unclear] — [region as stated]
    - Salary: [as published / Not stated] · Posted: [YYYY-MM-DD / Not stated]
    - Link: [URL] (via [source])
    - ⚠ [flag, only when Pipeline step 10 applies]
```

After the list, ask: "Which ones should I save to the tracker?"

- `save [numbers]` → append one row per job to the tracker sheet configured above (match columns by header name: Company, Role, Status `saved`, Job Link, Gaps). Ask before writing.

If nothing passes, say exactly: `No open, eligible matches found for this search.` and list which sources were checked.

## Rules

- Every fact about a job (title, location, salary, date, requirements) comes from the posting or API response. Use `Not stated` when absent. Never guess.
- Never show a job without the open check in Pipeline step 8.
- Never apply, message, or save to the tracker without the user's go-ahead.
- No match percentages or hiring-chance estimates; report must-haves covered as `X of Y`.
- Link to the original posting and name the source. Don't republish listings anywhere else.
- Keep output to the format above.
