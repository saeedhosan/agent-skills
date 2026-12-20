#!/usr/bin/env python3
"""Zero-token job scan: fetch, filter, dedupe and score jobs in code.

All settings come from the `## Configuration` block in SKILL.md (see config.py).

Usage:
  scan.py [--boards targets|all|none] [--feeds a,b] [--no-feeds] [--limit N]
          [--tracker-dump FILE.json] [--no-log] [--fresh] [--out FILE.jsonl]

  --boards targets  (default) ATS boards from references/target-companies.md
                    plus the active-boards file
  --boards all      every board in scan.boards_file (~13k, about 5-10 minutes);
                    rewrites the active-boards file with boards that had a
                    matching title, so later default runs cover them
  --boards none     job feeds only
  --feeds           comma list of feeds to run (default: scan.feeds)
  --limit N         how many ranked jobs to print (default: max_results)
  --tracker-dump    Google Sheets get_values JSON of the tracker tab; jobs
                    already there are skipped
  --history FILE    use this history file instead of the configured one
  --portal NAME     one portal only: himalayas, remoteok, jobicy, remotive,
                    wwr, linkedin (public guest search), hn, ats, or a
                    browser-only portal (wellfound, yc, bdjobs). If the script
                    can't fetch it, prints "FALLBACK browser" with URLs to open
                    and exits with code 3
  --import FILE     skip fetching; run the same filters, history check and
                    scoring on jobs collected in the browser (JSON lines)
  --source NAME     source label for --import rows
  --no-log          don't write to the history file
  --fresh           ignore history when filtering (still logs)
  --out             where to write full candidate records (default
                    /tmp/job-search/candidates.jsonl) for match.py or reading

Prints a counts line, then one line per ranked job:
  N. Verdict · Eligibility · Company — Title · Location · YYYY-MM-DD · salary · X/Y must-haves · gaps · flags · link

History: only jobs that reach scoring are logged to the history file: low-fit
ones as skipped (with the reason) and the printed ones as shown. Title, date,
employment and location drops are recomputed for free on every run, so they
are not logged.
"""
import concurrent.futures as cf
import csv
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import config  # noqa: E402
import history  # noqa: E402
import match  # noqa: E402

UA = "Mozilla/5.0 (job-search skill)"
TODAY = dt.datetime.now(dt.timezone.utc)


# ---------- HTTP ----------

def get(url, timeout=20, as_json=True, retries=1):
    last = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json, */*"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                body = r.read()
            return json.loads(body) if as_json else body.decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                return None
            last = e
        except Exception as e:  # network errors, bad JSON
            last = e
        time.sleep(1 + attempt)
    raise last


# ---------- helpers ----------

def to_date(v):
    """Parse epoch seconds/ms or ISO-ish strings to a date, else None."""
    if v in (None, ""):
        return None
    try:
        if isinstance(v, (int, float)) or re.fullmatch(r"\d{9,13}", str(v)):
            n = int(v)
            if n > 10**11:
                n //= 1000
            return dt.datetime.fromtimestamp(n, dt.timezone.utc).date()
        s = str(v).strip()
        try:
            return dt.datetime.fromisoformat(s.replace("Z", "+00:00")[:32]).date()
        except ValueError:
            from email.utils import parsedate_to_datetime
            return parsedate_to_datetime(s).date()
    except Exception:
        return None


def money(lo, hi, cur="", period=""):
    def n(x):
        try:
            x = float(x)
            return f"{x/1000:.0f}k" if x >= 1000 else f"{x:.0f}"
        except (TypeError, ValueError):
            return ""
    lo, hi = n(lo), n(hi)
    if not lo and not hi:
        return ""
    rng = f"{lo}-{hi}" if lo and hi and lo != hi else (lo or hi)
    return f"{(cur or '').upper()} {rng}{('/' + period[:2]) if period and period.lower() not in ('annual', 'year', 'yearly') else ''}".strip()


TRACKING = re.compile(r"^(utm_\w+|ref|refid|trk|trackingid|source|src|lever-origin|gh_src|campaign|medium|fbclid|gclid)$", re.I)


def clean_link(url):
    url = (url or "").strip()
    if not url.startswith("http"):
        return url
    p = urllib.parse.urlsplit(url)
    q = [(k, v) for k, v in urllib.parse.parse_qsl(p.query, keep_blank_values=True) if not TRACKING.match(k)]
    m = re.search(r"linkedin\.com/jobs/view/(?:[^/]*-)?(\d+)", url)
    if m:
        return f"https://www.linkedin.com/jobs/view/{m.group(1)}/"
    return urllib.parse.urlunsplit((p.scheme, p.netloc, p.path, urllib.parse.urlencode(q), ""))


def job(**kw):
    base = dict(company="", title="", location="", remote=None, employment="", posted=None,
                salary="", link="", source="", description="", regions=None)
    base.update(kw)
    base["company"] = (base["company"] or "").strip()
    base["title"] = re.sub(r"\s+", " ", base["title"] or "").strip()
    return base


# ---------- feeds ----------

def feed_himalayas(cfg, t):
    out = []
    terms = config.as_list(cfg.get("keywords")) + config.as_list(cfg.get("roles"))[:3]
    for q in dict.fromkeys(terms):
        url = "https://himalayas.app/jobs/api/search?" + urllib.parse.urlencode(
            {"q": q, "employment_type": "Full Time", "sort": "recent", "page": 1})
        d = get(url, t) or {}
        for j in d.get("jobs", []):
            regions = j.get("locationRestrictions") or []
            tz = j.get("timezoneRestrictions") or []
            out.append(job(company=j.get("companyName"), title=j.get("title"),
                           location=", ".join(regions) or "Worldwide", regions=regions, tz=tz, remote=True,
                           employment=j.get("employmentType", ""), posted=to_date(j.get("pubDate")),
                           salary=money(j.get("minSalary"), j.get("maxSalary"), j.get("currency"), j.get("salaryPeriod") or ""),
                           link=j.get("applicationLink") or j.get("guid"), source="Himalayas",
                           description=j.get("description", "")))
    return out


def feed_remoteok(cfg, t):
    d = get("https://remoteok.com/api", t) or []
    return [job(company=j.get("company"), title=j.get("position"), location=j.get("location") or "", remote=True,
                posted=to_date(j.get("epoch") or j.get("date")), salary=money(j.get("salary_min"), j.get("salary_max"), "USD"),
                link=j.get("url") or j.get("apply_url"), source="Remote OK", description=j.get("description", ""))
            for j in d[1:] if isinstance(j, dict)]


def feed_jobicy(cfg, t):
    out = []
    for tag in dict.fromkeys(config.as_list(cfg.get("keywords"))):
        d = get("https://jobicy.com/api/v2/remote-jobs?" + urllib.parse.urlencode({"count": 50, "tag": tag}), t) or {}
        for j in d.get("jobs", []):
            out.append(job(company=j.get("companyName"), title=j.get("jobTitle"), location=j.get("jobGeo") or "", remote=True,
                           employment=", ".join(config.as_list(j.get("jobType"))), posted=to_date(j.get("pubDate")),
                           salary=money(j.get("annualSalaryMin"), j.get("annualSalaryMax"), j.get("salaryCurrency")),
                           link=j.get("url"), source="Jobicy", description=j.get("jobDescription", "")))
    return out


def feed_remotive(cfg, t):
    d = get("https://remotive.com/api/remote-jobs?category=software-dev", t) or {}
    return [job(company=j.get("company_name"), title=j.get("title"), location=j.get("candidate_required_location") or "",
                remote=True, employment=j.get("job_type", ""), posted=to_date(j.get("publication_date")),
                salary=j.get("salary") or "", link=j.get("url"), source="Remotive", description=j.get("description", ""))
            for j in d.get("jobs", [])]


def feed_wwr(cfg, t):
    out = []
    for cat in ("remote-back-end-programming-jobs", "remote-full-stack-programming-jobs"):
        xml = get(f"https://weworkremotely.com/categories/{cat}.rss", t, as_json=False)
        if not xml:
            continue
        for it in ET.fromstring(xml.encode()).iter("item"):
            title = it.findtext("title") or ""
            company, _, role = title.partition(": ")
            out.append(job(company=company if role else "", title=role or title, location=it.findtext("region") or "",
                           remote=True, employment=it.findtext("type") or "", posted=to_date(it.findtext("pubDate")),
                           link=it.findtext("link"), source="We Work Remotely", description=it.findtext("description") or ""))
    return out


def feed_linkedin(cfg, t):
    """LinkedIn public guest search (no login, no user account)."""
    out, seen = [], set()
    days = int(cfg.get("posted_within_days") or 14)
    tpr = "r604800" if days <= 7 else "r2592000"
    geos = config.as_list((cfg.get("scan") or {}).get("linkedin_geo_ids")) or [None]
    for q, geo in [(q, g) for q in dict.fromkeys(config.as_list(cfg.get("roles"))) for g in geos]:
        for start in (0, 25):
            params = {"keywords": q, "f_WT": 2, "f_TPR": tpr, "f_JT": "F", "start": start}
            if geo:
                params["geoId"] = geo
            url = "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?" + urllib.parse.urlencode(params)
            try:
                body = get(url, t, as_json=False, retries=0) or ""
            except urllib.error.HTTPError as e:
                if e.code == 429 and out:  # rate limited: keep what we have
                    return out
                raise
            time.sleep(1.5)  # be gentle with the public endpoint
            cards = re.split(r"<li>", body)
            for c in cards:
                m = re.search(r"jobPosting:(\d+)", c)
                if not m or m.group(1) in seen:
                    continue
                seen.add(m.group(1))
                txt = lambda cls: html_text(re.search(r'class="[^"]*' + cls + r'[^"]*"[^>]*>(.*?)</', c, re.S))
                d = re.search(r'datetime="([\d-]+)"', c)
                out.append(job(company=txt("base-search-card__subtitle") or html_text(re.search(r'subtitle[^>]*>\s*<a[^>]*>(.*?)</a>', c, re.S)),
                               title=txt("base-search-card__title"), location=txt("job-search-card__location"), remote=True,
                               posted=to_date(d.group(1)) if d else None, link=f"https://www.linkedin.com/jobs/view/{m.group(1)}/",
                               source="LinkedIn", li=m.group(1)))
            if len(cards) < 10:
                break
    return out


def html_text(m):
    if not m:
        return ""
    import html as _h
    return re.sub(r"\s+", " ", _h.unescape(re.sub(r"<[^>]+>", " ", m.group(1)))).strip()


def feed_hn(cfg, t):
    """Latest HN 'Who is hiring?' thread via the Algolia API."""
    d = get("https://hn.algolia.com/api/v1/search_by_date?tags=story,author_whoishiring&query=hiring&hitsPerPage=5", t) or {}
    hit = next((h for h in d.get("hits", []) if "who is hiring" in (h.get("title") or "").lower()), None)
    if not hit:
        return []
    item = get(f"https://hn.algolia.com/api/v1/items/{hit['objectID']}", t) or {}
    posted = to_date(item.get("created_at"))
    out = []
    for c in item.get("children") or []:
        text = c.get("text") or ""
        first = html_text(re.match(r"(.*?)(<p>|$)", text, re.S))
        cells = [x.strip() for x in first.split("|")]
        if len(cells) < 2:
            continue
        loc = " | ".join(x for x in cells[2:] if re.search(r"remote|onsite|on-site|hybrid|[A-Z][a-z]+,", x, re.I))
        out.append(job(company=cells[0], title=first[:160], location=loc or first[:80],
                       remote=bool(re.search(r"\bremote\b", first, re.I)), posted=to_date(c.get("created_at")) or posted,
                       link=f"https://news.ycombinator.com/item?id={c.get('id')}", source="HN Who is Hiring", description=text))
    return out


FEEDS = {"himalayas": feed_himalayas, "remoteok": feed_remoteok, "jobicy": feed_jobicy,
         "remotive": feed_remotive, "wwr": feed_wwr, "linkedin": feed_linkedin, "hn": feed_hn}
BROWSER_ONLY = {"wellfound", "yc", "bdjobs"}



# ---------- ATS boards ----------

def board_ashby(slug, name, t, url=None):
    d = get(f"https://api.ashbyhq.com/posting-api/job-board/{slug}?includeCompensation=true", t)
    out = []
    for j in (d or {}).get("jobs", []):
        if j.get("isListed") is False:
            continue
        locs = [j.get("location") or ""] + [x.get("location", "") for x in j.get("secondaryLocations") or []]
        comp = (j.get("compensation") or {}).get("scrapeableCompensationSalarySummary") or ""
        out.append(job(company=name, title=j.get("title"), location=" | ".join(l for l in locs if l),
                       remote=j.get("isRemote") or j.get("workplaceType") == "Remote", employment=j.get("employmentType", ""),
                       posted=to_date(j.get("publishedAt")), salary=comp, link=j.get("jobUrl"), source="Ashby",
                       description=j.get("descriptionPlain") or j.get("descriptionHtml", "")))
    return out


def board_greenhouse(slug, name, t, url=None):
    d = get(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs", t)
    out = []
    for j in (d or {}).get("jobs", []):
        out.append(job(company=name or j.get("company_name"), title=j.get("title"),
                       location=(j.get("location") or {}).get("name", ""),
                       posted=to_date(j.get("first_published") or j.get("updated_at")), link=j.get("absolute_url"),
                       source="Greenhouse", gh=(slug, j.get("id"))))
    return out


def board_lever(slug, name, t, url=None):
    d = get(f"https://api.lever.co/v0/postings/{slug}?mode=json", t)
    out = []
    for j in d or []:
        c = j.get("categories") or {}
        locs = c.get("allLocations") or [c.get("location") or ""]
        desc = (j.get("descriptionPlain") or "") + "\n" + "\n".join(
            f"{x.get('text','')}\n{x.get('content','')}" for x in j.get("lists") or [])
        sr = j.get("salaryRange") or {}
        out.append(job(company=name, title=j.get("text"), location=" | ".join(l for l in locs if l),
                       remote=j.get("workplaceType") == "remote", employment=c.get("commitment", ""),
                       posted=to_date(j.get("createdAt")), salary=money(sr.get("min"), sr.get("max"), sr.get("currency"), sr.get("interval") or ""),
                       link=j.get("hostedUrl"), source="Lever", description=desc))
    return out


def board_workable(slug, name, t, url=None):
    d = get(f"https://apply.workable.com/api/v1/widget/accounts/{slug}?details=true", t)
    out = []
    for j in (d or {}).get("jobs", []):
        locs = j.get("locations") or [{"city": j.get("city"), "region": j.get("state"), "country": j.get("country")}]
        loc = " | ".join(", ".join(x for x in (l.get("city"), l.get("region"), l.get("country")) if x) for l in locs)
        out.append(job(company=name or (d or {}).get("name"), title=j.get("title"),
                       location=("Remote, " if j.get("telecommuting") else "") + loc if loc else ("Remote" if j.get("telecommuting") else ""),
                       remote=bool(j.get("telecommuting")), employment=j.get("employment_type") or "",
                       posted=to_date(j.get("published_on") or j.get("created_at")), link=j.get("url") or j.get("shortlink"),
                       source="Workable", description=j.get("description") or ""))
    return out


def board_smartrecruiters(slug, name, t, url=None):
    d = get(f"https://api.smartrecruiters.com/v1/companies/{slug}/postings?limit=100", t)
    out = []
    for j in (d or {}).get("content", []):
        l = j.get("location") or {}
        loc = l.get("fullLocation") or ", ".join(x for x in (l.get("city"), l.get("region"), l.get("country")) if x)
        out.append(job(company=name or (j.get("company") or {}).get("name"), title=j.get("name"),
                       location=("Remote, " if l.get("remote") else "") + (loc or ""), remote=bool(l.get("remote")),
                       employment=(j.get("typeOfEmployment") or {}).get("label") or "", posted=to_date(j.get("releasedDate")),
                       link=f"https://jobs.smartrecruiters.com/{slug}/{j.get('id')}", source="SmartRecruiters",
                       sr=(slug, j.get("id"))))
    return out


def board_recruitee(slug, name, t, url=None):
    d = get(f"https://{slug}.recruitee.com/api/offers/", t)
    out = []
    for j in (d or {}).get("offers", []):
        if j.get("status") not in (None, "published"):
            continue
        out.append(job(company=name or j.get("company_name"), title=j.get("title"),
                       location=("Remote, " if j.get("remote") else "") + (j.get("location") or j.get("country") or ""),
                       remote=bool(j.get("remote")), employment=j.get("employment_type_code") or "",
                       posted=to_date(j.get("published_at") or j.get("created_at")), link=j.get("careers_url"),
                       source="Recruitee", description=(j.get("description") or "") + "\n" + (j.get("requirements") or "")))
    return out


def board_personio(slug, name, t, url=None):
    host = urllib.parse.urlsplit(url).netloc if url and "personio" in url else f"{slug}.jobs.personio.de"
    xml = get(f"https://{host}/xml", t, as_json=False)
    out = []
    if not xml or not xml.lstrip().startswith("<"):
        return out
    for pos in ET.fromstring(xml.encode()).iter("position"):
        desc = "\n".join(f"{d.findtext('name') or ''}\n{d.findtext('value') or ''}" for d in pos.iter("jobDescription"))
        office = pos.findtext("office") or ""
        others = [o.text for o in pos.iter("office") if o.text][1:]
        out.append(job(company=name, title=pos.findtext("name"), location=" | ".join([office] + others),
                       remote=None, employment=pos.findtext("employmentType") or "", posted=to_date(pos.findtext("createdAt")),
                       link=f"https://{host}/job/{pos.findtext('id')}", source="Personio", description=desc))
    return out


BOARDS = {"ashby": board_ashby, "greenhouse": board_greenhouse, "lever": board_lever, "workable": board_workable,
          "smartrecruiters": board_smartrecruiters, "recruitee": board_recruitee, "personio": board_personio}


def greenhouse_detail(j, t):
    li = j.pop("li", None)
    if li and not j.get("description"):
        body = get(f"https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/{li}", t, as_json=False) or ""
        m = re.search(r'show-more-less-html__markup[^>]*>(.*?)</div>', body, re.S)
        j["description"] = m.group(1) if m else ""
        emp = re.search(r"Employment type\s*</h3>\s*<span[^>]*>\s*(.*?)\s*</span>", body, re.S)
        if emp:
            j["employment"] = emp.group(1).strip()
        return j
    sr = j.pop("sr", None)
    if sr and not j.get("description"):
        d = get(f"https://api.smartrecruiters.com/v1/companies/{sr[0]}/postings/{sr[1]}", t) or {}
        secs = (d.get("jobAd") or {}).get("sections") or {}
        j["description"] = "\n".join(f"{(v or {}).get('title', '')}\n{(v or {}).get('text', '')}" for v in secs.values())
        return j
    slug, jid = j.pop("gh", (None, None))
    if not slug or j.get("description"):
        return j
    d = get(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs/{jid}", t) or {}
    j["description"] = d.get("content", "")
    return j


def fetch_one(url, cfg):
    """Fetch one posting by URL from its ATS API (for match.py --url)."""
    t = int((cfg.get("scan") or {}).get("timeout_seconds") or 20)
    p = urllib.parse.urlsplit(url)
    parts = [x for x in p.path.split("/") if x]
    host = p.netloc.lower()
    try:
        if "ashbyhq.com" in host and len(parts) >= 2:
            return next((j for j in board_ashby(parts[0], parts[0], t) if parts[1] in (j["link"] or "")), None)
        if "lever.co" in host and len(parts) >= 2:
            d = get(f"https://api.lever.co/v0/postings/{parts[0]}/{parts[1]}", t)
            if d:
                c = d.get("categories") or {}
                return job(company=parts[0], title=d.get("text"), location=c.get("location", ""), link=url, source="Lever",
                           description=(d.get("descriptionPlain") or "") + "\n" + "\n".join(
                               f"{x.get('text','')}\n{x.get('content','')}" for x in d.get("lists") or []))
        if "greenhouse.io" in host:
            jid = re.search(r"/jobs/(\d+)", p.path) or re.search(r"gh_jid=(\d+)", p.query)
            if jid and parts:
                d = get(f"https://boards-api.greenhouse.io/v1/boards/{parts[0]}/jobs/{jid.group(1)}", t)
                if d:
                    return job(company=parts[0], title=d.get("title"), location=(d.get("location") or {}).get("name", ""),
                               link=url, source="Greenhouse", description=d.get("content", ""))
    except Exception:
        return None
    return None


def load_boards(cfg, mode):
    sc = cfg.get("scan") or {}
    boards = {}
    if mode == "all":
        path = config.path(sc.get("boards_file") or "data/boards.tsv")
        with open(path, encoding="utf-8") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                boards[(r["ats"], r["slug"].lower())] = (r["ats"], r["slug"], r["name"], r.get("careers_url") or "")
    # target companies always included
    tc = config.path("references/target-companies.md")
    if os.path.exists(tc):
        for line in open(tc, encoding="utf-8"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 4 and cells[2] in BOARDS and cells[3]:
                boards[(cells[2], cells[3].lower())] = (cells[2], cells[3], cells[0], "")
    act = config.path(sc.get("active_boards_file") or "")
    if mode != "all" and act and os.path.exists(act):
        with open(act, encoding="utf-8") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                boards[(r["ats"], r["slug"].lower())] = (r["ats"], r["slug"], r["name"], r.get("careers_url") or "")
    return list(boards.values())


# ---------- filters ----------

def words_rx(items):
    items = [re.escape(str(i).strip()) for i in config.as_list(items) if str(i).strip()]
    if not items:
        return None
    return re.compile(r"(?<![\w.#+])(" + "|".join(items) + r")(?![\w#+])", re.I)


LOC_NOISE = re.compile(r"\b(remote|fully|full[- ]time|work from home|wfh|distributed|hybrid|on-?site|in[- ]office|office|"
                       r"first|friendly|optional|flexible|based|only|or|and|the|of|in|any|location|locations|multiple|"
                       r"timezones?|time zones?|countries|country|eligible)\b|[^\w]+", re.I)


class Filters:
    def __init__(self, cfg):
        self.cfg = cfg
        exc = cfg.get("exclude") or {}
        loc = cfg.get("locations") or {}
        self.title_in = words_rx(cfg.get("title_include"))
        self.title_out = words_rx(exc.get("titles"))
        self.emp_out = words_rx(exc.get("employment"))
        self.company_out = words_rx(exc.get("companies"))
        self.allow = words_rx(config.as_list(loc.get("remote")) + config.as_list(loc.get("onsite")))
        self.onsite = words_rx(loc.get("onsite"))
        self.tz = loc.get("timezone_utc_offset")
        self.days = int(cfg.get("posted_within_days") or 14)

    def title(self, j):
        t = j["title"]
        if not t or (self.title_in and not self.title_in.search(t)):
            return "title"
        if self.title_out and self.title_out.search(t):
            return "title excluded: " + self.title_out.search(t).group(0)
        return None

    def date(self, j):
        if j["posted"] and (TODAY.date() - j["posted"]).days > self.days:
            return f"older than {self.days} days"
        return None

    def employment(self, j):
        if self.emp_out:
            m = self.emp_out.search(j.get("employment") or "") or self.emp_out.search(j["title"])
            if m:
                return "employment: " + m.group(0)
        if self.company_out and self.company_out.search(j["company"]):
            return "company excluded: " + self.company_out.search(j["company"]).group(0)
        return None

    def eligibility(self, j):
        """Return ('Confirmed'|'Unclear', None) or (None, reason)."""
        if j.get("regions") is not None:  # Himalayas: explicit country list, empty = worldwide
            if not j["regions"] or (self.allow and any(self.allow.search(r) for r in j["regions"])):
                tz = j.get("tz") or []
                if tz and self.tz is not None and int(self.tz) not in [int(x) for x in tz]:
                    return None, "timezone excludes UTC+%s" % self.tz
                return "Confirmed", None
            return None, "region: " + ", ".join(j["regions"][:3])
        loc = j.get("location") or ""
        if self.allow and self.allow.search(loc):
            return "Confirmed", None
        residue = LOC_NOISE.sub(" ", loc).strip()
        if not residue:
            if j.get("remote") is False:
                return None, "onsite, location not given"
            return "Unclear", None
        return None, "location: " + loc[:50]


# ---------- main ----------

def run(argv):
    cfg = config.load()
    sc = cfg.get("scan") or {}
    t = int(sc.get("timeout_seconds") or 20)
    conc = int(sc.get("concurrency") or 24)

    def opt(name, default=None):
        return argv[argv.index(name) + 1] if name in argv else default

    mode = opt("--boards", "targets")
    feeds = [] if "--no-feeds" in argv else (opt("--feeds") or ",".join(config.as_list(sc.get("feeds")))).split(",")
    feeds = [f.strip() for f in feeds if f.strip()]
    portal = (opt("--portal") or "").lower()
    browser_only = BROWSER_ONLY | {str(p).lower() for p in config.as_list(sc.get("browser_portals"))}
    imported = opt("--import")
    if portal in ("ats", "companies", "boards"):
        feeds = []
    elif portal:
        if portal not in FEEDS and portal not in browser_only:
            sys.exit(f"unknown portal '{portal}': use one of {', '.join(sorted(set(FEEDS) | browser_only | {'ats'}))}")
        feeds, mode = ([portal] if portal in FEEDS else []), "none"
        if portal in browser_only and portal not in FEEDS:
            fallback(cfg, portal, "no script source for this portal")
    if imported:
        feeds, mode = [], "none"
    limit = int(opt("--limit", cfg.get("max_results") or 5))
    out_path = opt("--out", "/tmp/job-search/candidates.jsonl")
    log = "--no-log" not in argv
    fresh = "--fresh" in argv
    hist_path = config.path((cfg.get("history") or {}).get("shared_file") or "")
    if not hist_path or not os.path.isdir(os.path.dirname(hist_path)):
        hist_path = config.path((cfg.get("history") or {}).get("file") or "history/seen.jsonl")  # local; csv or jsonl

    hist_path = opt("--history", hist_path)
    errors, jobs = [], []
    boards = load_boards(cfg, mode) if mode != "none" else []
    want_ats = config.as_list(sc.get("ats")) or list(BOARDS)
    boards = [b for b in boards if b[0] in BOARDS and b[0] in want_ats]
    started = time.time()
    breaker = {"ok": {}, "fail": {}, "blocked": set(), "skipped": {}}

    def run_board(a, s_, n, u):
        if a in breaker["blocked"]:
            breaker["skipped"][a] = breaker["skipped"].get(a, 0) + 1
            return None
        try:
            got = BOARDS[a](s_, n, t, u)
            breaker["ok"][a] = breaker["ok"].get(a, 0) + 1
            return got
        except urllib.error.HTTPError:
            breaker["ok"][a] = breaker["ok"].get(a, 0) + 1  # host reachable
            raise
        except Exception:
            breaker["fail"][a] = breaker["fail"].get(a, 0) + 1
            if breaker["fail"][a] >= 15 and not breaker["ok"].get(a):
                breaker["blocked"].add(a)  # host unreachable from here: skip the rest
            raise

    with cf.ThreadPoolExecutor(max_workers=conc) as ex:
        futs = {ex.submit(FEEDS[f], cfg, t): ("feed", f) for f in feeds if f in FEEDS}
        futs.update({ex.submit(run_board, a, s, n, u): ("board", (a, s, n, u)) for a, s, n, u in boards})
        board_hits = {}
        for fu in cf.as_completed(futs):
            kind, key = futs[fu]
            try:
                got = fu.result() or []
            except Exception as e:
                errors.append(f"{key if kind == 'feed' else key[0] + ':' + key[1]}: {type(e).__name__}")
                continue
            if kind == "board":
                if got is None and key[0] in breaker["blocked"]:
                    continue
                board_hits[key] = got
            jobs.extend(got)

    if portal and portal in FEEDS and (errors or not jobs):
        fallback(cfg, portal, "; ".join(errors) or "script found 0 jobs")
    if imported:
        jobs = load_import(imported)

    F = Filters(cfg)
    counts = {"fetched": len(jobs)}
    # title + date filter (not logged)
    stage = []
    for j in jobs:
        j["link"] = clean_link(j.get("link"))
        if F.title(j) == "title":
            continue
        stage.append(j)
    if mode == "all":
        act = config.path(sc.get("active_boards_file") or "")
        if act:
            os.makedirs(os.path.dirname(act), exist_ok=True)
            active = sorted({k for k, v in board_hits.items() if any(F.title(x) is None for x in v)})
            with open(act, "w", encoding="utf-8", newline="") as f:
                w = csv.writer(f, delimiter="\t", lineterminator="\n")
                w.writerow(["ats", "slug", "name", "careers_url"])
                w.writerows(active)
            counts["active boards"] = len(active)
    counts["title match"] = len(stage)

    # dedupe within this run
    seen, uniq = set(), []
    for j in stage:
        k = history.link_key(j["link"]) or history.company_role_key(j["company"], j["title"])
        if k and k in seen:
            continue
        seen.add(k)
        uniq.append(j)

    # history + tracker
    by_link, by_cr = history.index(history.load(hist_path)) if hist_path and not fresh else ({}, {})
    tr_link, tr_cr = {}, {}
    tdump = opt("--tracker-dump")
    if tdump:
        rows = history.load(tdump)
        for r in rows:
            r["link"] = r.get("link") or r.get("job link") or r.get("url") or ""
        tr_link, tr_cr = history.index(rows)
    known_hist = known_tr = 0
    fresh_jobs, skipped = [], []
    for j in uniq:
        lk, ck = history.link_key(j["link"]), history.company_role_key(j["company"], j["title"])
        if (lk and lk in tr_link) or (ck and ck in tr_cr):
            known_tr += 1
            continue
        hit = (by_link.get(lk) if lk else None) or (by_cr.get(ck) if ck else None)
        if hit:
            age = (TODAY.date() - (to_date(hit.get("first_seen")) or TODAY.date())).days
            if lk and lk in by_link or age <= int((cfg.get("history") or {}).get("repost_after_days") or 30):
                known_hist += 1
                continue
            j["flag_repost"] = hit.get("first_seen")
        if F.title(j) or F.date(j):
            continue  # excluded title or too old: cheap to recheck, not logged
        fresh_jobs.append(j)
    counts["in tracker"] = known_tr
    counts["seen before"] = known_hist

    # employment + eligibility (recomputed for free each run, so not logged)
    eligible, dropped = [], {}
    for j in fresh_jobs:
        r = F.employment(j)
        el = None
        if not r:
            el, r = F.eligibility(j)
        if r:
            key = r.split(":")[0]
            dropped[key] = dropped.get(key, 0) + 1
            continue
        j["eligibility"] = el
        eligible.append(j)
    counts["new"] = len(fresh_jobs)
    counts["eligible"] = len(eligible)

    # descriptions for greenhouse survivors, then score
    with cf.ThreadPoolExecutor(max_workers=min(conc, 8)) as ex:
        eligible = list(ex.map(lambda j: _safe_detail(j, t), eligible))
    ranked = []
    for j in eligible:
        s = match.score(j.get("description") or "", cfg)
        j["match"] = s
        region = next((f for f in s["flags"] if f.startswith("region")), None)
        if region and j["eligibility"] == "Unclear":
            skipped.append((j, region))
            continue
        if s["verdict"] == "Low fit" or any(f.startswith("excluded") for f in s["flags"]) or "contract" in s["flags"]:
            why = "low fit %d/%d" % (s["covered"], s["total"])
            if s["gaps"]:
                why += " (" + ", ".join(s["gaps"][:3]) + ")"
            if s["flags"]:
                why += "; " + "; ".join(s["flags"][:2])
            skipped.append((j, why))
            continue
        ranked.append(j)
    order = {"Apply": 0, "Apply after tailoring": 1, "Check manually": 2}
    ranked.sort(key=lambda j: (order.get(j["match"]["verdict"], 3), j["eligibility"] != "Confirmed",
                               -(j["match"]["covered"] - j["match"]["total"]), -(j["posted"] or dt.date(2000, 1, 1)).toordinal()))
    shown = ranked[:limit]

    # write candidates file (all ranked, full records)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        for j in ranked:
            rec = dict(j)
            rec["posted"] = j["posted"].isoformat() if j["posted"] else ""
            rec["description"] = match.plain(j.get("description") or "")[:6000]
            f.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")

    # log to history
    if log and hist_path:
        rows = [{"link": j["link"], "company": j["company"], "role": j["title"], "source": j["source"],
                 "first_seen": TODAY.date().isoformat(), "status": "skipped", "reason": r[:100]} for j, r in skipped]
        rows += [{"link": j["link"], "company": j["company"], "role": j["title"], "source": j["source"],
                  "first_seen": TODAY.date().isoformat(), "status": "shown", "reason": ""} for j in shown]
        have = {history.row_id(r) for r in history.load(hist_path)}
        new = []
        for r in rows:
            rid = history.row_id(r)
            if rid and rid not in have:
                have.add(rid)
                new.append(r)
        history.append_rows(hist_path, new)
        counts["logged"] = len(new)

    print(" · ".join(f"{v} {k}" for k, v in counts.items()) +
          f" · {len(ranked)} ranked · {len(boards)} boards · {time.time() - started:.0f}s" +
          (f" · {len(errors)} source errors" if errors else ""))
    for a in sorted(breaker["blocked"]):
        print(f"{a}: host unreachable from here, skipped {breaker['skipped'].get(a, 0)} boards")
    if dropped:
        print("dropped: " + ", ".join(f"{k} {v}" for k, v in sorted(dropped.items(), key=lambda x: -x[1])))
    errors = [e for e in errors if e.split(":")[0] not in breaker["blocked"]]
    if errors and len(errors) <= 8:
        print("errors: " + "; ".join(errors))
    for i, j in enumerate(shown, 1):
        m = j["match"]
        bits = [f"{i}. {m['verdict']} · {j['eligibility']} · {j['company']} — {j['title']}",
                j["location"][:60] or "-", j["posted"].isoformat() if j["posted"] else "no date",
                j["salary"] or "no salary", f"{m['covered']}/{m['total']} must-haves"]
        if m["gaps"]:
            bits.append("gaps: " + ", ".join(m["gaps"][:5]))
        flags = list(m["flags"]) + ([f"first seen {j['flag_repost']}, possibly reposted"] if j.get("flag_repost") else [])
        if not j["posted"]:
            flags.append("no posted date")
        if not (j.get("description") or "").strip():
            flags.append("no description fetched" + (f" ({j['detail_error']})" if j.get("detail_error") else ""))
        if flags:
            bits.append("⚠ " + "; ".join(flags))
        bits.append(j["link"])
        print(" · ".join(bits))
    if len(ranked) > limit:
        print(f"+{len(ranked) - limit} more ranked in {out_path}")
    if not portal and not imported:
        failed = sorted({e.split(":")[0] for e in errors if e.split(":")[0] in FEEDS})
        todo = failed + sorted(p for p in browser_only if p in config.as_list(sc.get("browser_portals")))
        if todo:
            print("browser next: " + ", ".join(todo) + " (open scan.browser_urls, then --import)")


def fallback(cfg, portal, why):
    """Tell the agent to use the browser, then exit 3."""
    urls = config.as_list(((cfg.get("scan") or {}).get("browser_urls") or {}).get(portal))
    print(f"FALLBACK browser · {portal} · {why}")
    for u in urls:
        print("open: " + u)
    print("Collect each job card as one JSON line {company, title, location, link, posted (YYYY-MM-DD), "
          "employment, salary, description (optional)} into /tmp/job-search/import.jsonl, then run: "
          f"scan.py --import /tmp/job-search/import.jsonl --source {portal}")
    sys.exit(3)


def load_import(path):
    src = None
    if "--source" in sys.argv:
        src = sys.argv[sys.argv.index("--source") + 1]
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            d = json.loads(line)
            out.append(job(company=d.get("company"), title=d.get("title") or d.get("role"), location=d.get("location") or "",
                           remote=d.get("remote"), employment=d.get("employment") or "", posted=to_date(d.get("posted")),
                           salary=d.get("salary") or "", link=d.get("link") or d.get("url") or "",
                           source=d.get("source") or src or "Browser", description=d.get("description") or ""))
    return out


def _safe_detail(j, t):
    keep = {k: j.get(k) for k in ("gh", "li", "sr") if j.get(k)}
    for attempt in range(3):
        try:
            return greenhouse_detail(j, t)
        except Exception as e:
            j.update(keep)
            j["detail_error"] = type(e).__name__
            time.sleep(2 * (attempt + 1))
    for k in ("gh", "li", "sr"):
        j.pop(k, None)
    return j


if __name__ == "__main__":
    run(sys.argv)
