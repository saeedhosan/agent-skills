---
name: job-outreach
description: Find the right person for a job (hiring manager, recruiter, or team engineer) and draft short, impact-first outreach (LinkedIn note, email, optional cover letter) from the user's resume. Use when the user runs /job-outreach or asks to reach out, contact a recruiter, or write a cover letter for a specific job.
metadata:
    version: "1.1.1"
---

# Job Outreach

Get a human to look at the application. Find one or two right people, write short messages that lead with a real result, and log the contact.

## Usage

- `/job-outreach [job URL | pasted job | tab]` — find contacts and draft messages
- `/job-outreach [company]` — use the tracker row for that company
- Optional: `cover` — also write a cover letter
- Optional: `referral [name]` — draft a referral ask to someone the user knows

## Sources

- Facts about the user: `references/master-resume.md`, then `references/resume-bullets.md` (both next to this file; skip "Verify before use" items unless confirmed). If neither file can be read, ask for the resume.
- If a tailored resume for this job was made earlier in the session, reuse the bullets it chose.
- Tracker: Google Sheet `1qcd8zZsj3K8LrtlHw9cY0mc0nPM5opfmtGYjquglIZw`, tab `Sheet1`. Match columns by header name in row 1.

## Step 1 — Get the job

- URL: WebFetch; if blocked or empty (LinkedIn, JS-heavy ATS), read it in the browser. Tab: read the active tab. Pasted: use as-is. Company only: take the Job Link from the tracker row.
- Extract company, exact role, team or product area, location rules, the top 3 must-haves, and any named contact (recruiter, "reports to", "apply to").

## Step 2 — Find contacts

Find up to 3 people, best first:

1. Person named in the posting.
2. Hiring manager: engineering manager, head of engineering, or CTO for the team (CTO or founder at companies under ~50 people).
3. Recruiter or talent partner who hires engineers at the company.
4. An engineer on the same team (for a referral or a question, not a direct ask for a job).

How to search:

- Web search: `"[company]" engineering manager [team]`, `"[company]" technical recruiter site:linkedin.com/in`, company team, about, and blog pages.
- Read LinkedIn pages in the browser when the user is signed in. Don't scrape at volume. Open only the profiles needed.
- Email: use only an address published by the company or the person (careers page, posting, GitHub, personal site), or the HR Email in the tracker. Never guess an address from a pattern. If none is found, LinkedIn is the channel.

For each contact give: name, title, why they're the right person, channel (LinkedIn URL or published email), and source link. If no person can be confirmed, say so and use the company's careers or hiring email.

Never use personal phone numbers or home addresses, even if found.

## Step 3 — Pick the hook

- Choose one result from the master resume that best matches the job's top must-have or the team's product. Prefer numbers: ~850ms → ~150ms queries, 30%+ order growth, up to 10 concurrent AI calls, tenant isolation in a multi-tenant SaaS.
- Add one specific link to the company only if it is real and checkable (their product, a recent post, an engineering blog article). No generic praise.

## Step 4 — Draft messages

### LinkedIn connection note (always)

- 100–150 characters (LinkedIn's limit is 300). One result, then the role.
- Example shape: "Hi Sara, I cut query time 850ms→150ms on a multi-tenant SaaS. Applied for your Backend Engineer role, would value connecting."

### LinkedIn message or email (when the channel allows it)

- Email subject: role and one hook, under 8 words ("Backend Engineer: Laravel, multi-tenant SaaS").
- Body: 3–5 short sentences.
    1. Applied for [role] (or interested in it), one line.
    2. One or two results that match their top must-haves.
    3. A small, clear ask: a 15-minute call, or who the right person is.
- Sign-off: name, LinkedIn, GitHub. No phone unless asked.

### Referral ask (`referral`)

- To someone the user knows: who you are to them, the role link, one line on fit, and an easy out ("No worries if it's not a fit").

### Cover letter (`cover`, or the posting asks for one)

- 150–250 words, 3 short paragraphs: why this role and company (specific), 2 matching results, a short close.
- Plain text, ready to paste or attach. If the user wants a file, offer a doc.

### Tone rules (all drafts)

- Lead with impact, not a stack list. At most 3 technologies per message.
- No "I hope this finds you well", "just checking in", "I'm passionate about", "I'd be a great fit", or "I came across your profile".
- No em dashes, no flattery, no AI phrasing Banned: spearheaded, leveraged, utilized, robust, seamless, cutting-edge, innovative, passionate, results-driven, dynamic, synergy, delve, landscape, pivotal, meticulous, holistic, empower, elevate, foster, "in today's fast-paced", "proven track record", "responsible for", "helped to".
- Use the contact's first name. Match the company's language (English unless the posting is in another language).
- Every claim must come from the resume sources. Never invent metrics or shared connections.

## Step 5 — Log it

After the user sends a message (they confirm), ask: "Log this in the tracker?" If yes, update the job's row:

- HR Email: the contact's email, or name + LinkedIn URL.
- Last contact: today, in `Mon D, YYYY` format.
- Notes / Next Steps: append `Outreach: [name, title] via [channel], [date]`.
- If the job isn't in the tracker, append a new row first: Company, Role, Status `applied` or `saved` (ask which), Job Link.

Show the change, get a yes, and never delete or overwrite a cell without asking.

## Output

```md
## [Company] — [Role]

Contacts

- [Name], [title] — [why] — [LinkedIn URL / email] ([source])

Hook: [the result used]

LinkedIn note ([N] chars)

> [text]

Email / message
Subject: [subject]

> [body]

Cover letter (only if requested)

> [text]
```

## Rules

- Never send messages, connection requests, or emails. Draft only. If a Gmail tool is available, offer to save the email as a draft.
- Never guess email addresses or contact details.
- Maximum 3 contacts per job. Don't message more than one person on the same team on the same day.
- Count characters for the LinkedIn note and show the count.
