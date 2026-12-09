# Agent Skills

A collection of reusable skill definitions for AI agents.

## Installation

Installs to all detected agents (opencode, hermes, openclaw, claude-code, codex etc.) at once:

```bash
# All skills
npx skills add saeedhosan/agent-skills

# Single skill to all agents
npx skills add saeedhosan/agent-skills -s owasp
npx skills add saeedhosan/agent-skills -s concise
npx skills add saeedhosan/agent-skills -s saas-idea
npx skills add saeedhosan/agent-skills -s job-interview
npx skills add saeedhosan/agent-skills -s job-match
npx skills add saeedhosan/agent-skills -s job-apply
npx skills add saeedhosan/agent-skills -s job-tracker
npx skills add saeedhosan/agent-skills -s job-outreach
npx skills add saeedhosan/agent-skills -s job-search
npx skills add saeedhosan/agent-skills -s job-setup
```

## Job skills setup

Run `/job-setup install` (or `/job-setup setup` if already installed). Each job skill stores your data in its own `user/` folder, created from its `templates/` folder. `user/` folders are git-ignored and kept on `/job-setup update`.

- `job-setup/user/profile.yaml` — name, contact, location, roles, filters (shared)
- `job-apply/user/` — master resume, reserve bullets, file settings
- `job-search/user/` — search settings, target companies
- `job-tracker/user/` — Google Sheet and follow-up settings

For web agents, set up locally, then zip and upload the configured skill folders.

## Usage

Skills are invoked in chat with `/` followed by the skill name:

| Command       | Skill                | Description                                                   |
| ------------- | -------------------- | ------------------------------------------------------------- |
| `/owasp`      | OWASP Security Audit | Run a standard OWASP security assessment across the codebase  |
| `/owasp deep` | OWASP Deep Audit     | Same as above with attacker mindset, deeper DB/infra scrutiny |
| `/concise`    | Concise Mode         | Switch the assistant to high-signal, low-fluff communication  |
| `/saas-idea`  | SaaS Idea Finder     | Guided interview to discover, validate, and shape a SaaS idea |
| `/job-interview` | Job Interview     | Realistic, company-aware mock interview with a scored report  |
| `/job-match`  | Job Match            | Match a job URL, pasted description, or browser tab to your resume |
| `/job-match all` | Job Match (list)  | Triage a job list (tab, list URL, or pasted) into apply/skip  |
| `/job-apply` | Job Apply            | Tailor a 1-page, ATS-optimized resume to a job posting        |
| `/job-tracker` | Job Tracker        | Log applications, update status, draft follow-ups, sync Gmail |
| `/job-outreach` | Job Outreach     | Find the hiring contact and draft short, impact-first outreach |
| `/job-setup` | Job Setup          | Set up, install, update, and check the job skills             |
| `/job-search` | Job Search         | Find open, eligible jobs across APIs, ATS boards, LinkedIn and more |

### Examples

```

/owasp
/owasp deep
/concise
/saas-idea I want to build a developer tool
/job-interview Stripe https://stripe.com/jobs/listing/... system design
/job-setup install
/job-setup setup job-apply
/job-setup update
/job-search
/job-search laravel developer remote
/job-match https://jobs.example.com/backend-engineer
/job-match tab
/job-match all
/job-apply https://jobs.example.com/backend-engineer
/job-tracker add https://jobs.example.com/backend-engineer
/job-tracker follow-ups
/job-outreach https://jobs.example.com/backend-engineer cover

```
