# job-search tests

From the repo root:

```bash
# offline unit + workflow tests (no network, ~1s)
python3 -m unittest discover -s job-search/tests -v

# live end-to-end check against real sources with your real config (~1 min).
# Uses a temp copy of the history file, so nothing real is written.
JOB_SEARCH_LIVE=1 python3 -m unittest job-search/tests/test_scripts.py -k Live -v
```

What the offline tests cover:
- config: the SKILL.md config block parses the same with PyYAML and the built-in parser
- history: link normalization, add/check/stats/sync, repost detection
- filters: title include/exclude, date, employment, company, location eligibility, Himalayas regions and timezones
- match: resume skills, verdicts, gaps, degree/region/years/contract flags, escaped HTML
- scan: link cleaning, date parsing, LinkedIn, WWR, Workable, SmartRecruiters, Recruitee and Personio parsing, skipping an unreachable ATS host, and the full pipeline with stubbed sources (dedupe, history skip, ranking, history logging, `--no-log`, `--tracker-dump`, `--portal` fallback exit code 3, failed feeds listed for the browser, `--import`)
