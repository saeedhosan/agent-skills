---
name: job-setup
description: Set up, install, update, and check the job skills (job-search, job-match, job-apply, job-tracker, job-outreach, job-interview). Asks the user for their profile, resume, search preferences, and tracker, then writes the shared data directory. Use when the user runs /job-setup or asks to set up, configure, install, or update the job skills.
---

# Job Setup

Configure the job skills once, keep personal data out of the skill files, and keep the skills up to date.

## Usage

- `/job-setup` — first-time setup (or re-run to review everything)
- `/job-setup install` — install all job skills
- `/job-setup update` — update the skills and ask only about new settings
- `/job-setup status` — check what is configured, missing, or broken
- `/job-setup edit [profile | search | resume | tracker | companies]` — change one section
- `/job-setup sync [to-drive | from-drive]` — copy the data between the local folder and Google Drive

## Data location

All job skills read personal data from the first of these that has `config.yaml`:

1. `$JOB_SKILLS_DIR` (environment variable), e.g. `export JOB_SKILLS_DIR=/path/to/job-skills`
2. `~/.job-skills/`
3. Google Drive folder titled `job-skills` (through the Google Drive connector)

Local agents (Claude Code, Codex, opencode) use 1 or 2. Web agents without a file system (claude.ai, ChatGPT) use 3. Keeping both a local folder and the Drive folder lets the skills work everywhere; use `sync` to keep them the same.

Contents:

```
config.yaml            # profile, search, resume, tracker, follow-up settings
master-resume.md       # every true fact; source for all tailoring
resume-bullets.md      # reserve bullets and alternate angles
target-companies.md    # company job boards to check directly
resumes/               # optional resume profiles used by /job-match
```

Templates for each file are in `templates/` next to this file. On Drive, upload files as plain text (no conversion to Google Docs) so they keep their names and format. Never write personal data into the skill folders: updates overwrite them.

## Skills

```yaml
repo: saeedhosan/agent-skills
skills: [job-setup, job-search, job-match, job-apply, job-tracker, job-outreach, job-interview]
```

## /job-setup (first run)

Find the data location first (order above). If `config.yaml` exists, show where it is, a short summary, and ask which sections to change (same as `edit`).

Otherwise choose where to create it:

- Shell or file access available: ask for a path (default `~/.job-skills/`). If it isn't `~/.job-skills/`, tell the user to set `JOB_SKILLS_DIR` to it. Offer to also create the Drive copy for web use.
- No file system but Google Drive connected: create the Drive folder `job-skills`.
- Neither: build the files in the conversation and give them to the user to save, then explain how to connect Drive.

Then go through the sections below in order.

Ask in small batches (3–4 questions at a time). Use a multiple-choice question tool when available. Show sensible defaults so the user can accept them. Never ask for something the user already gave in this conversation.

### 1. Profile

Name, email, phone (optional), city, country, timezone, LinkedIn, GitHub, portfolio (optional).

### 2. Search

- Target roles (e.g. Backend Engineer, Full-Stack Engineer) and keywords (core stack).
- Seniority: Entry-level, Mid-level, Senior.
- Work modes: Remote, Onsite, Hybrid. For remote, which regions they can legally work for (Worldwide, their continent, their country). For onsite, which cities.
- Local job boards for their country, if any (e.g. bdjobs for Bangladesh).
- Exclusions: agencies, contract/freelance, degree-required roles, title words to skip. Offer the template defaults.

### 3. Resume

- Ask for the current resume: a file, a Google Drive link, or pasted text.
- Build `master-resume.md` from it using the template. Show each section and ask the user to confirm or fix it. Ask for missing numbers on strong bullets; never invent them.
- Ask: "Any skills recruiters ask for that you don't have?" Write them under "Not experienced".
- Ask for older tailored resumes (a Drive folder or files) to build `resume-bullets.md`. Extract only bullets that add new facts or angles; put anything that conflicts with the master under "Verify before use". Skip if the user has none.
- Optional resume profiles for `/job-match` (e.g. backend, full-stack): save each as `resumes/[name].md` and set `default_profile`.
- Ask for the output file name pattern (default `{Name}_Resume_{Company}`).

### 4. Tracker

- Ask: use an existing Google Sheet (link) or create a new one?
- Existing: read row 1 and check it has the headers listed in the `job-tracker` skill. List any missing headers and offer to add them (never rename or delete the user's columns without asking).
- New: create a sheet named "Job Tracker" with those headers, freeze row 1, and add the Status dropdown with the allowed statuses from `job-tracker`.
- Ask for a Google Drive folder for tailored resume PDFs (or offer to create "Job Resumes").
- Save `sheet_id`, `tab`, and `resumes_folder`.

### 5. Target companies (optional)

- Ask for a list of companies (names, careers URLs, or a file).
- For each, find the job system: try the Ashby, Lever, and Greenhouse public endpoints with the likely slug (see `templates/target-companies.md`); if none respond, use the careers URL as `page`; if no careers page is found, mark `unconfirmed`. Never guess a slug that didn't respond.
- Write `target-companies.md`.

### 6. Connections

Check what the job skills need and report each as ready or missing:

- Google Sheets and Google Drive (tracker, resume uploads)
- Gmail (`/job-tracker sync`, saving drafts)
- Browser access (LinkedIn and other boards)
- Shell with curl (faster API calls in `/job-search`)

For a missing connection, say which skills it affects. Don't block setup on it.

### 7. Write and confirm

Write `config.yaml` and the other files to the chosen location(s). Show the file list and a 5-line summary. Suggest a first command: `/job-search`.

## install

1. Check that Node.js and `npx` are available. If not, tell the user to install Node.js first.
2. For each skill in the list, run: `npx skills add saeedhosan/agent-skills -s [skill]`.
3. Report which installed and which failed. Then run `/job-setup` if no data location exists.

Web agents can't run `npx`. If there is no shell:

- Claude (claude.ai): tell the user to download each skill folder from `https://github.com/saeedhosan/agent-skills` as a `.zip` and upload it in Settings → Capabilities → Skills (or wherever their plan lists skills).
- Other web agents: show the skill files to paste or upload, following that product's skill or instructions feature.
- Local machine available later: show the `npx` commands for the user to run there.

## update

1. Record the current `job-setup` version of `templates/config.yaml` keys.
2. Update the skills: if `npx skills --help` lists an update command, use it; otherwise re-run the `install` commands. In a web agent, follow the `install` web steps with the new files.
3. Compare the new `templates/config.yaml` with the user's `config.yaml`. For each new key, ask the user (show the default). Never change existing values.
4. Report updated skills and any new settings.

## sync

Copy data between the local folder (1 or 2) and the Drive folder (3). Needs both file access and the Drive connector.

- `to-drive`: for each file, create or update the file with the same name in Drive `job-skills` (and `resumes/`).
- `from-drive`: download each Drive file and write it to the local folder.
- No direction given: compare modified times per file and propose the newer copy for each. Show the plan and get a yes.

Never delete files on either side. Report which files were copied.

## status

Check and report each line as OK, Missing, or Broken (with the reason):

- Data location found: which one (env var path, `~/.job-skills/`, or Drive), and whether a second copy exists and differs
- `config.yaml`: required fields filled (profile name and email, search roles, tracker sheet)
- `master-resume.md`: exists and has Experience and Skills sections
- `resume-bullets.md`, `target-companies.md`, resume profiles: exist (optional)
- Tracker sheet: reachable, headers match
- Resumes folder: reachable
- Target companies: spot-check up to 5 `ashby`/`lever`/`greenhouse` rows; flag any that return an error
- Connections from step 6
- Installed skills: list which of the job skills are present

End with the one most important fix, if any.

## edit

Run only the matching first-run section, show old → new for each changed value, and write after the user confirms.

## Rules

- Personal data goes only in the data location (local folder or Drive), never in skill folders or the skills repo.
- Never invent resume facts, metrics, or company slugs.
- Show changes before writing files or sheets; one confirmation can cover a batch the user has seen.
- Never delete the user's files, sheet rows, or columns.
- Keep each message short: a few questions or a short summary at a time.
