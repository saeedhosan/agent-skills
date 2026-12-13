---
name: job-tracker
description: Track job applications in the user's Google Sheets job tracker. Add jobs, check for duplicates, update status, list and draft follow-ups, sync replies from Gmail, and show stats. Use when the user runs /job-tracker or asks to log, update, or review job applications, or when /job-match or /job-apply needs a duplicate check.
metadata:
  version: "1.0.0"
---

# Job Tracker

Keep the user's Google Sheet job tracker accurate with as little typing as possible.

## Usage

- `/job-tracker check [company] [role] [job link]` — find earlier applications to the same company or job (called by `/job-match` and `/job-apply`)
- `/job-tracker add [job URL | pasted job | tab]` — log a new application
- `/job-tracker update [company or row] [status / note]` — change a row
- `/job-tracker follow-ups` — list due follow-ups with drafted messages
- `/job-tracker sync` — check Gmail for replies and suggest status changes
- `/job-tracker stats` — summary of the last 30 days
- `/job-tracker` with no argument — show `follow-ups`, then `stats`

## Configuration

```yaml
sheet:
  id: 1qcd8zZsj3K8LrtlHw9cY0mc0nPM5opfmtGYjquglIZw
  tab: Sheet1
  header_row: 1
resumes_folder: 1g4ZVWoL_lcGO7CHZXQVYUspm3CNF2sSV   # Drive folder for tailored resume PDFs
date_format: "Mon D, YYYY"                          # e.g. Dec 9, 2026
follow_up:
  first_after_days: 7
  next_after_days: 7      # counted from Last contact
  max_follow_ups: 2
  ghosted_after_days: 30  # from Applied at, with no reply
```

## Columns

Read row 1 each run and map columns by header name, not by letter. Expected headers:

| Header | Meaning |
|---|---|
| Company | Company name as the posting shows it |
| Role | Exact job title |
| Status | One of the allowed statuses below |
| Follow-up | Follow-up log, e.g. `1-follow-up sent (email, Dec 9)` |
| Mock Interview | Interview rounds done or scheduled, e.g. `1-round HR Screen` |
| Applied at | Date applied |
| Job Link | Posting URL, or `mailto:` for email applications |
| Gaps | Missing must-have skills, comma-separated, or `-` |
| Resume Version | Drive link to the exact resume sent, or the version name |
| Notes / Next Steps | Short next action or context |
| Location | Work mode and region, e.g. `Remote - Global`, `Onsite - Dhaka` |
| Match Score % | ATS match from `/job-apply`, e.g. `90%`, or `-` |
| Other sources | Other links to the same job |
| HR Email | Recruiter or HR contact |
| Interview Experience | Notes after each interview round |
| Last contact | Date of the last message sent or received |

If a header is missing or renamed, tell the user and stop before writing. Never add, delete, rename, or reorder columns unless the user asks.

## Allowed statuses

`draft`, `saved`, `applied`, `screening`, `interview`, `assessment`, `offer`, `rejected`, `ghosted`, `withdrawn`

The sheet has a dropdown with exactly these values. Never write any other status.

## Reading dates

Existing rows use mixed formats (`October 18, 2026`, `Nov 7 2026`, `Dec 9`). When a date has no year, use the current year unless that puts it in the future, then use the previous year. Write every new or changed date as `date_format`.

## check

Read-only duplicate check. `/job-match` and `/job-apply` run it before they analyze or tailor anything; `add` runs it at step 3.

1. Input: company, role, and job link from the caller's job text.
2. Read the whole sheet and map columns by header name.
3. Match a row when any of these is true:
   - Company matches, ignoring case, spaces, punctuation, and suffixes (Inc, LLC, Ltd, Limited, GmbH, PLC)
   - Job Link matches after stripping tracking parameters and trailing slashes
   - The link appears anywhere in the row (Notes, other link columns)
4. Classify each matched row:
   - `Same job` — same link, or the same or near-identical title (ignore word order, "Full stack" vs "Fullstack", and parentheses), unless the seniority differs (Senior vs not, I vs II)
   - `Same company, other job` — everything else
5. Report one line per matched row: row number, Role, Status, Applied at, Job Link, and the class. Never write to the sheet.
6. Tell the caller what to do:
   - No match → `No earlier applications` and continue.
   - `Same job` → stop. Ask the user: skip, follow up on the existing row instead, or apply anyway. A job posted on several boards (LinkedIn, Lever, company site) is still the same job.
   - `Same company, other job` → show the rows and continue, so the user can mention the other application if useful.

## add

1. Get the job text: WebFetch the URL; if blocked or empty (LinkedIn, JS-heavy ATS), read it in the browser. For `tab`, read the active tab. For pasted text, use it as-is.
2. Extract Company, Role, Location (work mode + region as stated; `Remote - missing` if remote with no region), and the cleanest Job Link (strip tracking parameters; LinkedIn → `https://www.linkedin.com/jobs/view/<id>/`).
3. Duplicate check: run `check`. If it finds the `Same job`, show that row and ask whether to update it instead (append the new link and date to Notes / Next Steps) rather than adding a row.
4. Fill from `/job-apply` if it ran in this session: Match Score %, Gaps (`Missing` list), Resume Version. Upload the tailored PDF to `resumes_folder` (a subfolder named after the company if one exists) and use its Drive link.
5. Defaults: Status `applied`, Applied at today, Last contact today. Empty fields get `-`.
6. Show the row as a short bullet list and ask for confirmation, then append it after the last row with data.

## update

- Find the row by company (and role if the company has several rows) or by row number. If more than one row matches, ask which.
- Status changes must use an allowed status. Map plain words: "HR call" → `screening`, "take-home" → `assessment`, "no reply" → `ghosted`.
- Interview rounds: append to Mock Interview (`2-round technical (Dec 12)`); notes from the round go to Interview Experience.
- Sent a follow-up: increase the count in Follow-up (`1-follow-up sent` → `2-follow-up sent (email, Dec 16)`) and set Last contact to today.
- Append to Notes / Next Steps and Interview Experience; never replace existing text there without asking.
- Show old → new for each changed cell, then write.

## follow-ups

A row is due when Status is `applied`, `screening`, or `assessment` and:

- No follow-up yet and Applied at is `first_after_days` or more ago, or
- Follow-ups sent < `max_follow_ups` and Last contact (or Applied at if empty) is `next_after_days` or more ago.

Also list rows where Applied at is `ghosted_after_days` or more ago with `max_follow_ups` sent and no reply. Suggest `ghosted`, but don't change them without a yes.

Skip rows whose Follow-up or Notes say not to follow up (e.g. `no follow-up`).

For each due row, draft one message:

- LinkedIn note: 100–150 characters. Email: 2–3 short sentences with a subject line.
- Lead with one result that fits the role, then a short ask. No stack lists, no "just checking in", no AI tone.
- Use HR Email if present; otherwise say where to send it (LinkedIn recruiter, company careers email).

Drafts are for the user to send. Don't send anything. If a Gmail tool is available, offer to save an email as a draft. After the user says it's sent, update Follow-up and Last contact.

## sync

1. Search Gmail from the last 30 days for messages from or mentioning each tracked company with Status `applied`, `screening`, `interview`, or `assessment`.
2. Classify each match: rejection, interview invite, assessment / take-home, offer, recruiter reply, or automated receipt (ignore receipts).
3. Show suggested changes as `Company — Role: applied → rejected (email Dec 8)` and update only the rows the user approves. Set Last contact to the email date.
4. Never reply to, label, archive, or delete emails during sync.

## stats

For the last 30 days by Applied at:

- Applications: total, and per week
- By status: count for each status in use
- Response rate: rows past `applied` (any reply, including rejection) ÷ total
- Interview rate: rows that reached `screening` or later ÷ total
- Follow-ups due now: count
- Top gaps: the 3 most common skills in the Gaps column

## Output

Keep chat output short. Use bullets. Use a table only for `follow-ups` with more than 3 rows or when the user asks.

## Rules

- Always show the planned change and get a yes before writing to the sheet. One yes can cover a batch the user has seen.
- Never delete rows. Suggest `withdrawn` or `ghosted` instead.
- Never invent company, role, location, dates, or contacts. Use `-` when unknown.
- Never send emails or messages on the user's behalf.
- If the sheet can't be reached, say so and show the row so the user can paste it.
