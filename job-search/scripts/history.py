#!/usr/bin/env python3
"""Job-search history helper: check, add and count jobs in the history CSV.

The model never reads the history file. It pipes candidate jobs in and reads
one short line back per job.

File: CSV with header link,company,role,source,first_seen,status,reason

Usage:
  history.py check FILE [--repost-days N] < candidates.tsv
      stdin: one job per line, tab-separated: link<TAB>company<TAB>role
      stdout: one line per job, same order:
        NEW     <link>
        SEEN    <link>  <first_seen> <status> <reason>   (same job, skip it)
        REPOST  <link>  <first_seen> <status> <reason>   (same company + role,
                new link, first seen more than N days ago: show with a flag)
  history.py add FILE < jobs.tsv
      stdin: link<TAB>company<TAB>role<TAB>source<TAB>status<TAB>reason
      Appends with today's date. Skips a job already in the file with the
      same status. Prints "added N, skipped M".
  history.py stats FILE
      Prints totals by status, source and month.

Standard library only. Never rewrites or reorders existing lines.
"""
import csv
import datetime as dt
import io
import os
import re
import sys
from collections import Counter
from urllib.parse import parse_qs, urlsplit

HEADER = ["link", "company", "role", "source", "first_seen", "status", "reason"]
STATUSES = {"shown", "skipped", "expired"}
# Query params that identify a job; every other param is tracking noise.
ID_PARAMS = ("currentjobid", "gh_jid", "jk", "jobid", "job_id", "id", "lever-source")
LEGAL = r"\b(inc|incorporated|llc|ltd|limited|gmbh|corp|corporation|co|plc|bv|ab|sa|srl|pte|pty|technologies|technology)\b"
LEVELS = r"\b(senior|sr|junior|jr|mid|level|i{1,3}|iv|remote|worldwide|global|apac|emea)\b"


def norm_text(s, extra=None):
    s = (s or "").lower()
    s = re.sub(r"\(.*?\)", " ", s)
    s = re.sub(LEGAL, " ", s)
    if extra:
        s = re.sub(extra, " ", s)
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return " ".join(s.split())


def link_key(url):
    """Stable key for a job link, or '' if it doesn't point at one job."""
    url = (url or "").strip()
    if not url.lower().startswith("http"):
        return ""
    p = urlsplit(url)
    host = p.netloc.lower().removeprefix("www.")
    path = re.sub(r"/+$", "", p.path)
    path = re.sub(r"/(apply|application|applications)$", "", path, flags=re.I)
    q = {k.lower(): v[0] for k, v in parse_qs(p.query).items()}
    if "linkedin.com" in host:
        m = re.search(r"/jobs/view/(?:[^/]*-)?(\d+)", path) or re.search(r"(\d{6,})", q.get("currentjobid", ""))
        return f"linkedin:{m.group(1)}" if m else ""
    for k in ID_PARAMS:
        if k in q and q[k]:
            return f"{host}{path.lower()}?{k}={q[k]}"
    # A board or company root (one path segment or none) is not one job.
    if path.count("/") < 2:
        return ""
    return f"{host}{path.lower()}"


def company_role_key(company, role):
    c, r = norm_text(company), norm_text(role, LEVELS)
    return f"{c}|{r}" if c and r else ""


def load(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def index(rows):
    by_link, by_cr = {}, {}
    for r in rows:
        for idx, key in ((by_link, link_key(r.get("link"))), (by_cr, company_role_key(r.get("company"), r.get("role")))):
            if key:
                idx.setdefault(key, r)  # keep the first (oldest) sighting
    return by_link, by_cr


def read_stdin(ncols):
    for line in sys.stdin:
        line = line.rstrip("\n")
        if not line.strip():
            continue
        parts = (line.split("\t") + [""] * ncols)[:ncols]
        yield [p.strip() for p in parts]


def info(r):
    return f"{r.get('first_seen','')} {r.get('status','')} {r.get('reason','')}".strip()


def cmd_check(path, repost_days):
    by_link, by_cr = index(load(path))
    today = dt.date.today()
    for link, company, role in read_stdin(3):
        lk, ck = link_key(link), company_role_key(company, role)
        hit = by_link.get(lk) if lk else None
        if hit:
            print(f"SEEN\t{link}\t{info(hit)}")
            continue
        hit = by_cr.get(ck) if ck else None
        if hit:
            try:
                age = (today - dt.date.fromisoformat(hit.get("first_seen", ""))).days
            except ValueError:
                age = 0
            tag = "REPOST" if age > repost_days else "SEEN"
            print(f"{tag}\t{link}\t{info(hit)}")
            continue
        print(f"NEW\t{link}")


def cmd_add(path):
    rows = load(path)
    seen = {(link_key(r.get("link")) or company_role_key(r.get("company"), r.get("role")), r.get("status", "")) for r in rows}
    today = dt.date.today().isoformat()
    out, skipped = [], 0
    for link, company, role, source, status, reason in read_stdin(6):
        status = status.lower() or "skipped"
        if status not in STATUSES:
            sys.exit(f"bad status '{status}' for {link}: use shown, skipped or expired")
        key = (link_key(link) or company_role_key(company, role), status)
        if not key[0] or key in seen:
            skipped += 1
            continue
        seen.add(key)
        out.append([link, company, role, source, today, status, reason])
    if out:
        new_file = not os.path.exists(path) or os.path.getsize(path) == 0
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        if new_file:
            w.writerow(HEADER)
        w.writerows(out)
        with open(path, "a", newline="", encoding="utf-8") as f:
            f.write(buf.getvalue())
            f.flush()
            os.fsync(f.fileno())
        if len(load(path)) < len(rows) + len(out):
            sys.exit("write check failed: re-run add")
    print(f"added {len(out)}, skipped {skipped}")


def cmd_stats(path):
    rows = load(path)
    print(f"total {len(rows)}")
    for field, fn in (("status", lambda r: r.get("status", "")),
                      ("source", lambda r: r.get("source", "")),
                      ("month", lambda r: r.get("first_seen", "")[:7])):
        c = Counter(fn(r) or "-" for r in rows)
        print(f"{field}: " + ", ".join(f"{k} {v}" for k, v in c.most_common()))


def main(argv):
    if len(argv) < 3 or argv[1] not in ("check", "add", "stats"):
        sys.exit(__doc__)
    cmd, path = argv[1], argv[2]
    repost = 30
    if "--repost-days" in argv:
        repost = int(argv[argv.index("--repost-days") + 1])
    {"check": lambda: cmd_check(path, repost), "add": lambda: cmd_add(path), "stats": lambda: cmd_stats(path)}[cmd]()


if __name__ == "__main__":
    main(sys.argv)
