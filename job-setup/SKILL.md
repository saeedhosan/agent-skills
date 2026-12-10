---
name: job-setup
description: Set up, check, and update the job skills (job-apply, job-match, job-search, job-tracker, job-outreach, job-interview) with the user's own data. Use when the user runs /job-setup or asks to configure, personalize, check, or update the job skills.
metadata:
  version: "1.0.0"
---

# Job Setup

Personalize the installed job skills with the user's data. Skills are installed the usual way, e.g. `npx skills add saeedhosan/agent-skills -s job-tracker`. The job skills ship with the maintainer's data as working examples; setup replaces it with the user's.

## Usage

- `/job-setup setup [skill]` — ask for the user's data and apply it to all installed job skills, or to one
- `/job-setup update [skill]` — check for newer versions, update, and re-apply the user's data
- `/job-setup status` — one line per skill: version, personalized or not
- `/job-setup` with no argument — same as `status`, then offer `setup` for anything not personalized

## Where things live

- Installed skills sit next to this one: `../job-apply/`, `../job-match/`, and so on.
- The user's data is saved once in this skill's `user/` folder, so it can be re-applied after updates:
  - `user/profile.yaml` — answers, in the format below
  - `user/master-resume.md`, `user/resume-bullets.md` — resume facts, same structure as job-apply's `references/` files
  - `user/target-companies.md` — company boards, same structure as job-search's `references/target-companies.md`
  - `user/resumes/[profile].md` — optional resume versions for job-match

`user/profile.yaml` format:

```yaml
name: ""
email: ""
phone: ""            # optional
city: ""
country: ""
timezone: ""         # e.g. UTC+6
linkedin: ""
github: ""
portfolio: ""        # optional
search:
  roles: []
  keywords: []
  seniority: [Mid-level, Senior]
  employment: full-time
  work_modes: [Remote]
  remote_regions: [Worldwide]
  onsite_cities: []
  local_boards: []
  no_degree: true
  exclude: [agencies, freelance, contract, part-time, internship]
resume:
  file_name: "{Name}_Resume_{Company}"
  profiles: []       # optional, e.g. [backend, full_stack]
tracker:
  sheet_id: ""
  tab: Sheet1
  resumes_folder: "" # optional Drive folder ID
  date_format: "Mon D, YYYY"
  follow_up: {first_after_days: 7, next_after_days: 7, max_follow_ups: 2, ghosted_after_days: 30}
```

## Skills

```yaml
repo: saeedhosan/agent-skills
skills: [job-apply, job-match, job-search, job-tracker, job-outreach, job-interview]
```

## setup [skill]

### 1. Collect

Ask only what the target skills need. Ask 3–4 questions at a time, use a multiple-choice question tool when available, and show defaults. If the user already has the data (a file, folder, or link), read it instead of asking.

- **Profile** (all skills): name, email, phone, city, country, timezone, LinkedIn, GitHub, portfolio.
- **Search** (job-search, job-match): roles, keywords, seniority, work modes, remote regions they can work for, onsite cities, local job boards, degree rule, exclusions.
- **Resume** (job-apply, job-match, job-outreach, job-search): build `user/master-resume.md` from the user's resume, section by section, confirming each. Ask for missing numbers on strong bullets; never invent them. Ask which skills they don't have; list them under "Not experienced". Older tailored resumes (optional) → new facts into `user/resume-bullets.md`, conflicts under "Verify before use". Ask the output file name pattern.
- **Tracker** (job-tracker, job-search, job-outreach): Google Sheet link (or offer to create "Job Tracker" with the job-tracker columns and Status dropdown), tab, resumes Drive folder (optional), follow-up defaults.
- **Companies** (job-search, optional): names or careers URLs. For each, try the Ashby, Lever, and Greenhouse endpoints with the likely slug; else use the careers URL as `page`; else `unconfirmed`. Never write a slug that didn't respond.

Save everything in `user/` before applying.

### 2. Apply

Edit only the installed copies listed below. Show a short summary of the files to change, get one yes, then write.

**job-apply**
- `references/master-resume.md` ← `user/master-resume.md`
- `references/resume-bullets.md` ← `user/resume-bullets.md` (or headings only)
- `SKILL.md`: the header line `location (…)` → `[city], [country] · [work mode]`; the file names line → the user's pattern.

**job-match**
- `## Configuration` block: `resume.profiles` → the user's versions in `resumes/` (or one `default` profile using a copy of the master resume); remove `fallback` links; `candidate` → user's location, timezone, employment, work modes, degree rule, exclusions.
- `resumes/` ← `user/resumes/` (delete the shipped example resumes).
- Location Rule, Eligibility, and All Mode lines: replace the example country, timezone, and regions with the user's.

**job-search**
- `## Configuration` block → user's roles, keywords, seniority, locations, employment, exclusions, and tracker sheet.
- `references/target-companies.md` ← `user/target-companies.md` (or headings only).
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
2. Read the same field from `https://raw.githubusercontent.com/saeedhosan/agent-skills/main/[skill]/SKILL.md`.
3. List outdated skills as `[skill] 1.0.0 → 1.1.0` with `npx skills add saeedhosan/agent-skills -s [skill]`. Run it if the user says yes and a shell is available. Updating job-setup itself: copy `user/` aside first and put it back after.
4. Re-run **Apply** for every updated skill using the saved `user/` data, with no questions. If the new version has a setting the saved data lacks, ask for it.
5. Report what was updated and re-applied.

If neither copy has `metadata.version`, treat the skill as up to date.

## status

Read frontmatter only, plus a search of each skill for the shipped example values. One line per skill:

`[skill] v[version] — personalized | example data | not installed`

Then the single most important fix, if any.

## Rules

- Edit installed skill copies only, never the repo.
- Never invent resume facts, metrics, or company slugs.
- Never delete the user's files in `user/`.
- Keep messages short: a few questions or a short summary at a time.
