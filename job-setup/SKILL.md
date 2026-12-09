---
name: job-setup
description: Install, set up, update, and check the job skills (job-search, job-match, job-apply, job-tracker, job-outreach, job-interview). Use when the user runs /job-setup or asks to install, configure, or update the job skills.
metadata:
  version: "1.0.0"
---

# Job Setup

Install the job skills and fill each skill's `user/` folder with the user's own data.

## Usage

- `/job-setup install [skill]` — install all job skills, or reinstall one, then run `setup` for any skill not yet set up
- `/job-setup setup [skill]` — set up all skills, or reconfigure one
- `/job-setup update [skill]` — update all skills, or one, if a newer version exists
- `/job-setup status` — one line per skill: version, set up or missing
- `/job-setup` with no argument — same as `status`, then offer `setup` for anything missing

## How data is stored

- Each skill keeps the user's data in its own `user/` folder, created from its `templates/` folder.
- The shared profile (name, contact, location, roles, filters) is `job-setup/user/profile.yaml`. Other skills read it as `../job-setup/user/profile.yaml`.
- The master resume is owned by job-apply (`job-apply/user/master-resume.md`). Other skills read it in place; never copy it.
- `user/` folders are never part of the repo, so installs and updates never ship anyone's data.

## Skills

```yaml
repo: saeedhosan/agent-skills
skills: [job-setup, job-apply, job-tracker, job-search, job-match, job-outreach, job-interview]
```

Setup order follows this list: profile first, then the resume, then the rest.

## install [skill]

1. For each skill (or the one named), run `npx skills add saeedhosan/agent-skills -s [skill]`.
2. Before reinstalling a skill that has a `user/` folder, copy that folder aside and restore it after the install.
3. Report installed and failed skills in one line each.
4. Run `setup` for every installed skill that has `templates/` but no `user/` folder.

If there is no shell, show the commands for the user to run.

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

1. Read the installed `metadata.version` from each skill's frontmatter (frontmatter only).
2. Read the same field from the repo: `https://raw.githubusercontent.com/saeedhosan/agent-skills/main/[skill]/SKILL.md`.
3. For each skill with a newer version: copy `user/` aside, reinstall it, restore `user/`.
4. Compare each updated skill's `templates/` files with its `user/` files. For each new key or section, ask the user (show the default). Never change existing values.
5. Report `[skill] 1.0.0 → 1.1.0` per updated skill, or "All up to date".

## status

Read frontmatter and list `user/` folders only. One line per skill:

`[skill] v[version] — set up | missing: [files] | no setup needed`

Then the single most important fix, if any.

## Rules

- User data goes only in `user/` folders.
- Never invent resume facts, metrics, or company slugs.
- Never delete `user/` folders or files.
- Keep messages short: a few questions or a short summary at a time.
