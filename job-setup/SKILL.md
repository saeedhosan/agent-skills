---
name: job-setup
description: Set up, check, and update the job skills (job-search, job-match, job-apply, job-tracker, job-outreach, job-interview). Use when the user runs /job-setup or asks to configure, check, or update the job skills.
metadata:
  version: "1.0.0"
---

# Job Setup

Fill each job skill's `user/` folder with the user's own data. Skills are installed the usual way, e.g. `npx skills add saeedhosan/agent-skills -s job-tracker`.

## Usage

- `/job-setup setup [skill]` — set up all skills, or reconfigure one
- `/job-setup update [skill]` — check for newer versions and ask about new settings
- `/job-setup status` — one line per skill: version, set up or missing
- `/job-setup` with no argument — same as `status`, then offer `setup` for anything missing

## How data is stored

- Each skill keeps the user's data in its own `user/` folder, created from its `templates/` folder.
- The shared profile (name, contact, location, roles, filters) is `job-setup/user/profile.yaml`. Other skills read it as `../job-setup/user/profile.yaml`.
- The master resume is owned by job-apply (`job-apply/user/master-resume.md`). Other skills read it in place; never copy it.
- `user/` folders are never part of the repo, so no one's data is shipped.

## Skills

```yaml
repo: saeedhosan/agent-skills
skills: [job-setup, job-apply, job-tracker, job-search, job-match, job-outreach, job-interview]
```

Setup order follows this list: profile first, then the resume, then the rest. Only set up skills that are installed; for missing ones, show the `npx skills add` command.

## setup [skill]

For this skill (job-setup), set up the profile:

1. Copy `templates/profile.yaml` to `user/profile.yaml` if missing.
2. Ask, in two short batches: name, email, phone (optional), city, country, timezone, LinkedIn, GitHub, portfolio (optional); then target roles, work modes, remote regions they can work for, onsite cities, and exclusions. Show the template defaults so the user can accept them.

For any other skill:

1. Read only that skill's `## Setup` section (not the whole file) and follow it.
2. Create `user/` from `templates/` before writing. Never overwrite an existing `user/` file without showing old → new and getting a yes.

General rules:

- Ask 3–4 questions at a time. Use a multiple-choice question tool when available.
- If the user already has the data somewhere (a file, folder, or link), read it instead of asking.
- Skills with no files of their own (job-match, job-outreach, job-interview) need nothing; say so in one line.
- End with the files written and a suggested first command: `/job-search`.

## update [skill]

1. Read the installed `metadata.version` from each job skill's frontmatter (frontmatter only).
2. Read the same field from the repo: `https://raw.githubusercontent.com/saeedhosan/agent-skills/main/[skill]/SKILL.md`.
3. List outdated skills as `[skill] 1.0.0 → 1.1.0` with the command to update each: `npx skills add saeedhosan/agent-skills -s [skill]`. Run it if the user says yes and a shell is available. Before running it, copy that skill's `user/` folder aside; afterwards, put it back if it is missing.
4. After updating, compare each skill's `templates/` with its `user/` files. Ask about each new key or section (show the default). Never change existing values.

## status

Read frontmatter and list `user/` folders only. One line per skill:

`[skill] v[version] — set up | missing: [files] | no setup needed | not installed`

Then the single most important fix, if any.

## Rules

- User data goes only in `user/` folders.
- Never invent resume facts, metrics, or company slugs.
- Never delete `user/` folders or files.
- Keep messages short: a few questions or a short summary at a time.
