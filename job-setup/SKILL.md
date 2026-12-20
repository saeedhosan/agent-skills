---
name: job-setup
description: Set up, check, and update the job skills (job-apply, job-match, job-search, job-tracker, job-outreach, job-interview) with the user's own data. Use when the user runs /job-setup or asks to configure, personalize, check, or update the job skills.
metadata:
  version: "1.1.0"
---

# Job Setup

Personalize the installed job skills with the user's data. Skills are installed the usual way, e.g. `npx skills add saeedhosan/agent-skills -s job-tracker`. The job skills ship with the maintainer's data as working examples; setup replaces it with the user's.

## Usage

- `/job-setup setup [skill]` — ask for the user's data and apply it to all installed job skills, or to one
- `/job-setup update [skill]` — check for newer versions, update, and re-apply the user's data
- `/job-setup status` — one line per skill: version, personalized or not
- `/job-setup` with no argument — same as `status`, then offer `setup` for anything not personalized

## How it works

- Each job skill is independent and keeps its own data in its own files: `references/`, `resumes/`, and its `## Configuration` block. Installed skills sit next to this one: `../job-apply/`, `../job-match/`, and so on.
- `setup` writes the user's data straight into those files. Nothing is stored in job-setup.
- When several skills need the same answer (name, location, tracker sheet), ask once and write it to each.

## Skills

```yaml
repo: saeedhosan/agent-skills
skills: [job-apply, job-match, job-search, job-tracker, job-outreach, job-interview]
```

## setup [skill]

### 1. Collect

Ask only what the target skills need. Ask 3–4 questions at a time, use a multiple-choice question tool when available, and show the skill's current values as defaults. If the user already has the data (a file, folder, or link), read it instead of asking. If another installed skill is already personalized, reuse its values (e.g. the master resume, sheet ID) instead of asking again.

- **Profile** (all skills): name, email, phone, city, country, timezone, LinkedIn, GitHub, portfolio.
- **Search** (job-search, job-match): roles, keywords, seniority, years of experience, work modes, remote regions they can work for (as written on job posts, e.g. Worldwide, APAC, their country), onsite cities, timezone (UTC offset), employment types they accept, local job boards, degree rule, exclusions (title words, employment types, company types, keywords). Offer job-search's current `title_include` and `exclude` lists as defaults and let the user add or remove words.
- **Resume** (job-apply, job-match, job-outreach, job-search): build the master resume from the user's resume, in the structure of job-apply's `references/master-resume.md`, section by section, confirming each. Ask for missing numbers on strong bullets; never invent them. Ask which skills they don't have; list them under "Not experienced". Older tailored resumes (optional) → new facts as reserve bullets, conflicts under "Verify before use". Ask the output file name pattern.
- **Tracker** (job-tracker, job-search, job-outreach): Google Sheet link (or offer to create "Job Tracker" with the job-tracker columns and Status dropdown), tab, resumes Drive folder (optional), follow-up defaults.
- **Companies** (job-search, optional): names or careers URLs. For each, try the Ashby, Lever, and Greenhouse endpoints with the likely slug; else use the careers URL as `page`; else `unconfirmed`. Never write a slug that didn't respond.

### 2. Apply

Edit only the installed copies listed below. Show a short summary of the files to change, get one yes, then write.

**job-apply**
- `references/master-resume.md` ← the master resume
- `references/resume-bullets.md` ← the reserve bullets (or headings only)
- `SKILL.md`: the header line `location (…)` → `[city], [country] · [work mode]`; the file names line → the user's pattern.

**job-match**
- `## Configuration` block: `resume.profiles` → the user's versions in `resumes/` (or one `default` profile using a copy of the master resume); remove `fallback` links; `candidate` → user's location, timezone, employment, work modes, degree rule, exclusions.
- `resumes/` ← the user's resume versions (delete the shipped example resumes).
- Location Rule, Eligibility, and All Mode lines: replace the example country, timezone, and regions with the user's.

**job-search**
- `## Configuration` block → `roles`, `keywords`, `seniority`, `experience_years`, `title_include` (title words that make a job relevant: built from the roles), `locations.remote` / `locations.onsite` / `locations.timezone_utc_offset`, `employment`, `exclude.titles` / `exclude.employment` / `exclude.companies` / `exclude.keywords` / `exclude.degree_required`, and the tracker sheet. In `scan`: keep `feeds`; set `browser_portals` (add a local board if the user has one), `browser_urls` (search URLs for those portals with the user's roles and region), and `linkedin_geo_ids` (LinkedIn region ids for where they can work; Worldwide 92000000, APAC 91000003). Keep `boards_file`; point `history.shared_file` and `scan.active_boards_file` at the user's shared folder, or remove them for a local-only setup.
- Validate: run `python3 -m unittest discover -s ../job-search/tests` (the config test checks the block parses), then `python3 ../job-search/scripts/scan.py --no-log --limit 3` as a first run. Fix the config if either fails.
- `references/target-companies.md` ← the user's companies (or headings only).
- Local board and eligibility lines: replace the example country, city, timezone, and boards with the user's.

**job-tracker**
- `## Configuration` block → user's sheet ID, tab, resumes folder, date format, follow-up settings.
- Location example in Columns: replace the example city.

**job-outreach**
- Sources: tracker sheet ID and tab → the user's.
- Hook examples: replace the example metrics with a real one from the user's master resume.

**job-interview** — nothing to change.

After writing, search each edited skill for the shipped example values (the maintainer's name, city, country, timezone, sheet ID, Drive links) and report any left over.

End with the files changed and a first command to try: `/job-search`.

## update [skill]

1. Read `metadata.version` from each installed job skill's frontmatter (frontmatter only).
2. Read the same field from `https://raw.githubusercontent.com/saeedhosan/agent-skills/main/[skill]/SKILL.md`. If neither copy has a version, treat the skill as up to date.
3. List outdated skills as `[skill] 1.0.0 → 1.1.0` with `npx skills add saeedhosan/agent-skills -s [skill]`. Continue only if the user says yes.
4. For each outdated skill that is personalized: copy its personalized files (`references/`, `resumes/`) aside and note its `## Configuration` values and the lines changed by **Apply**.
5. Run the update command (or show it if there is no shell).
6. Re-apply the saved files and values with no questions. If the new version adds a setting, ask for it.
7. Report what was updated and re-applied.

## status

Read frontmatter only, plus a search of each skill for the shipped example values. One line per skill:

`[skill] v[version] — personalized | example data | not installed`

Then the single most important fix, if any.

## Rules

- Edit installed skill copies only, never the repo.
- Never invent resume facts, metrics, or company slugs.
- Never delete the user's personalized files; when replacing them, show what changes first.
- Keep messages short: a few questions or a short summary at a time.
