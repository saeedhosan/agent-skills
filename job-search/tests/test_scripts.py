"""Offline tests for the job-search scripts. No network: HTTP is stubbed.

Run from the repo root:
  python3 -m unittest discover -s job-search/tests -v
"""
import contextlib
import datetime as dt
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(os.path.dirname(HERE), "scripts")
sys.path.insert(0, SCRIPTS)

import config  # noqa: E402
import history  # noqa: E402
import match  # noqa: E402
import scan  # noqa: E402

TODAY = dt.date.today()
RECENT = (TODAY - dt.timedelta(days=2)).isoformat()
OLD = (TODAY - dt.timedelta(days=40)).isoformat()

RESUME = """# Resume
## Skills inventory
- PHP, Laravel, Node.js, TypeScript, React, MySQL, PostgreSQL, Redis, Docker, AWS, REST APIs, GraphQL
## Experience
- 5+ years building SaaS
## Not experienced (never claim)
- Terraform, Rust, React Native
"""


def make_cfg(tmp):
    resume = os.path.join(tmp, "resume.md")
    with open(resume, "w") as f:
        f.write(RESUME)
    return {
        "roles": ["Backend Engineer"],
        "keywords": ["Laravel"],
        "title_include": ["backend", "full stack", "software engineer", "php"],
        "locations": {"remote": ["Worldwide", "Anywhere", "APAC", "Bangladesh"], "onsite": ["Dhaka"], "timezone_utc_offset": 6},
        "employment": ["full-time"],
        "posted_within_days": 14,
        "max_results": 5,
        "experience_years": 5,
        "exclude": {"titles": ["Staff", "Manager", "Frontend"], "employment": ["contract", "part-time"],
                    "keywords": ["WordPress"], "companies": ["staffing"], "degree_required": True},
        "resume": resume,
        "history": {"shared_file": os.path.join(tmp, "history.csv"), "repost_after_days": 30},
        "scan": {"feeds": ["fake"], "browser_portals": ["wellfound"], "concurrency": 4, "timeout_seconds": 5,
                 "browser_urls": {"wellfound": ["https://wellfound.com/role/r/backend-engineer"]}},
    }


GOOD_DESC = """About the role
Requirements
- 4+ years with PHP and Laravel
- MySQL, Redis, REST APIs
- Docker and AWS
Nice to have
- Kubernetes
Benefits
- Remote
"""


class ConfigTest(unittest.TestCase):
    def test_mini_yaml_subset(self):
        text = """
roles: [A, B c]   # comment
n: 14
flag: true
nested:
  inner: [x, "y, z"]
  deep:
    k: v
items:
  - https://example.com/a?b=1#frag
  - two
"""
        d = config.mini_yaml(text)
        self.assertEqual(d["roles"], ["A", "B c"])
        self.assertEqual(d["n"], 14)
        self.assertIs(d["flag"], True)
        self.assertEqual(d["nested"]["deep"]["k"], "v")
        self.assertEqual(d["items"], ["https://example.com/a?b=1#frag", "two"])

    def test_skill_config_parses_same_with_both_parsers(self):
        with open(os.path.join(os.path.dirname(SCRIPTS), "SKILL.md"), encoding="utf-8") as f:
            text = f.read()
        block = re.search(r"## Configuration.*?```ya?ml\n(.*?)```", text, re.S).group(1)
        mini = config.mini_yaml(block)
        for key in ("roles", "locations", "employment", "exclude", "history", "scan"):
            self.assertIn(key, mini)
        try:
            import yaml
        except ImportError:
            self.skipTest("PyYAML not installed")
        self.assertEqual(yaml.safe_load(block), mini)

    def test_path_resolution(self):
        self.assertEqual(config.path("/abs/x"), "/abs/x")
        self.assertTrue(config.path("data/boards.tsv").endswith(os.path.join("job-search", "data", "boards.tsv")))


class HistoryTest(unittest.TestCase):
    def test_link_key(self):
        k = "linkedin:4503980025"
        self.assertEqual(history.link_key("https://www.linkedin.com/jobs/view/4503980025/?trk=x"), k)
        self.assertEqual(history.link_key("https://www.linkedin.com/jobs/search/?currentJobId=4503980025&keywords=php"), k)
        self.assertEqual(history.link_key("https://www.linkedin.com/jobs/view/backend-engineer-at-acme-4503980025"), k)
        self.assertEqual(history.link_key("https://jobs.lever.co/acme/abc-123/apply"),
                         history.link_key("https://jobs.lever.co/acme/abc-123?utm_source=x"))
        self.assertIn("gh_jid=77", history.link_key("https://www.fivetran.com/careers/job?gh_jid=77&utm=1"))
        self.assertEqual(history.link_key("https://weworkremotely.com"), "")
        self.assertEqual(history.link_key("-"), "")

    def test_company_role_key(self):
        self.assertEqual(history.company_role_key("Supabase Inc.", "Senior Software Engineer – Pipelines"),
                         history.company_role_key("supabase", "Software Engineer, Pipelines"))

    def run_cli(self, *args, stdin=""):
        return subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "history.py"), *args],
                              input=stdin, capture_output=True, text=True, check=True).stdout

    def test_add_check_stats_sync(self):
        with tempfile.TemporaryDirectory() as tmp:
            csvf, jl = os.path.join(tmp, "h.csv"), os.path.join(tmp, "local", "seen.jsonl")
            out = self.run_cli("add", csvf, stdin="https://jobs.lever.co/acme/1\tAcme\tBackend Engineer\tLever\tskipped\tUS only\n"
                                                   "https://jobs.lever.co/acme/1\tAcme\tBackend Engineer\tLever\tskipped\tdup\n")
            self.assertIn("added 1, skipped 1", out)
            out = self.run_cli("check", csvf, stdin="https://jobs.lever.co/acme/1/apply\tx\ty\nhttps://new.example/jobs/9\tNew\tDev\n")
            self.assertTrue(out.splitlines()[0].startswith("SEEN"))
            self.assertTrue(out.splitlines()[1].startswith("NEW"))
            self.assertIn("total 1", self.run_cli("stats", csvf))
            os.makedirs(os.path.dirname(jl))
            with open(jl, "w") as f:
                f.write(json.dumps({"company": "Zeta", "role": "Node Engineer", "link": "https://jobs.ashbyhq.com/zeta/abc",
                                    "source": "Ashby", "first_seen": RECENT, "status": "shown", "reason": ""}) + "\n")
            out = self.run_cli("sync", csvf, jl)
            self.assertIn("added 1", out)
            self.assertEqual(len(history.load(csvf)), 2)
            self.assertEqual(len(history.load(jl)), 2)
            self.assertIn("added 0", self.run_cli("sync", csvf, jl))

    def test_old_company_role_is_repost(self):
        with tempfile.TemporaryDirectory() as tmp:
            csvf = os.path.join(tmp, "h.csv")
            history.append_rows(csvf, [{"link": "https://jobs.ashbyhq.com/x/1", "company": "X", "role": "Backend Engineer",
                                        "source": "Ashby", "first_seen": OLD, "status": "shown", "reason": ""}])
            out = self.run_cli("check", csvf, stdin="https://jobs.ashbyhq.com/x/2\tX\tBackend Engineer\n")
            self.assertTrue(out.startswith("REPOST"))


class FiltersTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.F = scan.Filters(make_cfg(self.tmp.name))

    def tearDown(self):
        self.tmp.cleanup()

    def j(self, **kw):
        base = dict(company="Acme", title="Backend Engineer", location="Remote", posted=TODAY)
        base.update(kw)
        return scan.job(**base)

    def test_title(self):
        self.assertIsNone(self.F.title(self.j()))
        self.assertEqual(self.F.title(self.j(title="Product Designer")), "title")
        self.assertIn("excluded", self.F.title(self.j(title="Staff Backend Engineer")))

    def test_date(self):
        self.assertIsNone(self.F.date(self.j()))
        self.assertIsNotNone(self.F.date(self.j(posted=TODAY - dt.timedelta(days=30))))
        self.assertIsNone(self.F.date(self.j(posted=None)))

    def test_employment_and_company(self):
        self.assertIsNotNone(self.F.employment(self.j(employment="Contract")))
        self.assertIsNotNone(self.F.employment(self.j(title="Backend Engineer (Part-time)")))
        self.assertIsNotNone(self.F.employment(self.j(company="Best Staffing Ltd")))
        self.assertIsNone(self.F.employment(self.j(employment="FullTime")))

    def test_eligibility(self):
        cases = {"Remote - Worldwide": "Confirmed", "Anywhere in the World": "Confirmed", "Dhaka": "Confirmed",
                 "Remote (EMEA, APAC)": "Confirmed", "Remote": "Unclear", "": "Unclear",
                 "Remote - US": None, "New York, NY": None, "USA Only": None, "Remote (Americas or Europe)": None}
        for loc, want in cases.items():
            self.assertEqual(self.F.eligibility(self.j(location=loc))[0], want, loc)

    def test_himalayas_regions_and_timezone(self):
        self.assertEqual(self.F.eligibility(self.j(regions=[]))[0], "Confirmed")
        self.assertEqual(self.F.eligibility(self.j(regions=["Bangladesh", "India"]))[0], "Confirmed")
        self.assertIsNone(self.F.eligibility(self.j(regions=["United States"]))[0])
        self.assertIsNone(self.F.eligibility(self.j(regions=[], tz=[-5, -4]))[0])
        self.assertEqual(self.F.eligibility(self.j(regions=[], tz=[5, 6]))[0], "Confirmed")


class MatchTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.cfg = make_cfg(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_resume_profile(self):
        have, never = match.resume_profile(self.cfg["resume"])
        self.assertIn("Laravel", have)
        self.assertEqual(never, {"Terraform", "Rust", "React Native"})

    def test_apply(self):
        r = match.score(GOOD_DESC, self.cfg)
        self.assertEqual(r["verdict"], "Apply")
        self.assertEqual(r["covered"], r["total"])
        self.assertIn("Kubernetes", r["nice_missing"])

    def test_never_skill_is_low_fit(self):
        r = match.score("Requirements\n- Rust, PHP, MySQL, Redis\n", self.cfg)
        self.assertEqual(r["verdict"], "Low fit")
        self.assertIn("Rust (never)", r["gaps"])

    def test_few_terms_check_manually(self):
        self.assertEqual(match.score("Requirements\n- PHP\n", self.cfg)["verdict"], "Check manually")

    def test_flags(self):
        degree = "Requirements\n- Bachelor's degree in Computer Science required\n- PHP, MySQL, Redis\n"
        self.assertIn("degree", match.score(degree, self.cfg)["flags"])
        self.assertNotIn("degree", match.score(degree + "- or equivalent experience\n", self.cfg)["flags"])
        r = match.score("Requirements\n- 8+ years of PHP, MySQL, Redis\n- Must be based in the United States\n", self.cfg)
        self.assertTrue(any(f.startswith("region") for f in r["flags"]))
        self.assertIn("years 8+", r["flags"])
        self.assertEqual(r["verdict"], "Apply after tailoring")
        self.assertIn("contract", match.score("This is a contract role. PHP MySQL Redis", self.cfg)["flags"])

    def test_escaped_html(self):
        esc = "&lt;h3&gt;Requirements&lt;/h3&gt;&lt;ul&gt;&lt;li&gt;PHP&lt;/li&gt;&lt;li&gt;Laravel&lt;/li&gt;&lt;li&gt;MySQL&lt;/li&gt;&lt;/ul&gt;"
        self.assertEqual(match.score(esc, self.cfg)["total"], 3)

    def test_case_sensitive_terms(self):
        self.assertNotIn("Go", match.terms_in("we go fast and rest well"))
        self.assertIn("Go", match.terms_in("Experience with Go and REST"))
        self.assertNotIn("Java", match.terms_in("JavaScript"))


LI_HTML = """<li>
  <div class="base-card" data-entity-urn="urn:li:jobPosting:4501234567">
    <h3 class="base-search-card__title">
      Senior Backend Engineer
    </h3>
    <h4 class="base-search-card__subtitle"><a href="x">Acme &amp; Co</a></h4>
    <span class="job-search-card__location">Asia Pacific</span>
    <time class="job-search-card__listdate" datetime="2026-12-18">2 days ago</time>
</li>"""

WWR_RSS = """<?xml version="1.0"?><rss><channel>
<item><title>Acme: Senior Backend Engineer</title><region>Anywhere in the World</region><type>Full-Time</type>
<pubDate>Fri, 18 Dec 2026 10:00:00 +0000</pubDate><link>https://weworkremotely.com/remote-jobs/acme-senior-backend?utm_source=rss</link>
<description>PHP Laravel</description></item></channel></rss>"""


class ScanParseTest(unittest.TestCase):
    def test_clean_link(self):
        self.assertEqual(scan.clean_link("https://x.com/jobs/1?utm_source=a&gh_jid=5&ref=b"), "https://x.com/jobs/1?gh_jid=5")
        self.assertEqual(scan.clean_link("https://www.linkedin.com/jobs/view/backend-at-acme-123456/?trk=x"),
                         "https://www.linkedin.com/jobs/view/123456/")

    def test_to_date(self):
        self.assertEqual(scan.to_date("2026-12-18T10:00:00Z"), dt.date(2026, 12, 18))
        self.assertEqual(scan.to_date(1797734404), scan.to_date(1797734404000))
        self.assertEqual(scan.to_date("Fri, 18 Dec 2026 10:00:00 +0000"), dt.date(2026, 12, 18))
        self.assertIsNone(scan.to_date("soon"))

    def test_linkedin_cards(self):
        with mock.patch.object(scan, "get", side_effect=lambda url, *a, **k: LI_HTML if "start=0" in url else ""), \
             mock.patch.object(scan.time, "sleep"):
            jobs = scan.feed_linkedin({"roles": ["Backend Engineer"], "scan": {}}, 5)
        self.assertEqual(len(jobs), 1)
        j = jobs[0]
        self.assertEqual((j["company"], j["title"], j["location"]), ("Acme & Co", "Senior Backend Engineer", "Asia Pacific"))
        self.assertEqual(j["link"], "https://www.linkedin.com/jobs/view/4501234567/")

    def test_wwr_rss(self):
        with mock.patch.object(scan, "get", return_value=WWR_RSS):
            jobs = scan.feed_wwr({}, 5)
        self.assertEqual(jobs[0]["company"], "Acme")
        self.assertEqual(jobs[0]["title"], "Senior Backend Engineer")
        self.assertEqual(jobs[0]["posted"], dt.date(2026, 12, 18))


def feed_jobs():
    def mk(**kw):
        base = dict(company="Acme", title="Backend Engineer", location="Remote - Worldwide", remote=True,
                    posted=scan.to_date(RECENT), source="Fake", description=GOOD_DESC)
        base.update(kw)
        return scan.job(**base)
    return [
        mk(link="https://jobs.example.com/acme/1?utm_source=x"),                                    # ranked
        mk(link="https://jobs.example.com/acme/1"),                                                 # same job twice
        mk(link="https://jobs.example.com/b/2", company="Beta", location="Remote - US"),            # location drop
        mk(link="https://jobs.example.com/c/3", company="Gamma", title="Staff Backend Engineer"),   # title excluded
        mk(link="https://jobs.example.com/d/4", company="Delta", posted=scan.to_date(OLD)),         # too old
        mk(link="https://jobs.example.com/e/5", company="Eps", description="Requirements\n- Rust, Terraform, React Native, PHP\n"),  # low fit
        mk(link="https://jobs.example.com/f/6", company="Phi", title="Designer"),                   # title miss
        mk(link="https://jobs.example.com/g/7", company="Seen Co"),                                 # in history
    ]


class ScanRunTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.cfg = make_cfg(self.tmp.name)
        self.hist = self.cfg["history"]["shared_file"]
        history.append_rows(self.hist, [{"link": "https://jobs.example.com/g/7", "company": "Seen Co", "role": "Backend Engineer",
                                         "source": "Fake", "first_seen": RECENT, "status": "shown", "reason": ""}])
        self.out = os.path.join(self.tmp.name, "cand.jsonl")

    def tearDown(self):
        self.tmp.cleanup()

    def run_scan(self, *args, feeds=None):
        feeds = feeds if feeds is not None else {"fake": lambda cfg, t: feed_jobs()}
        buf = io.StringIO()
        argv = ["scan.py", *args, "--boards", "none", "--out", self.out]
        with mock.patch.object(config, "load", return_value=self.cfg), mock.patch.dict(scan.FEEDS, feeds), \
             mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(buf):
            code = 0
            try:
                scan.run(argv)
            except SystemExit as e:
                code = e.code if isinstance(e.code, int) else 1
        return code, buf.getvalue()

    def test_pipeline(self):
        code, out = self.run_scan()
        self.assertEqual(code, 0, out)
        lines = [l for l in out.splitlines() if re.match(r"\d+\. ", l)]
        self.assertEqual(len(lines), 1, out)
        self.assertIn("Apply · Confirmed · Acme — Backend Engineer", lines[0])
        self.assertIn("https://jobs.example.com/acme/1", lines[0])
        self.assertNotIn("utm_source", lines[0])
        self.assertIn("1 seen before", out)
        self.assertIn("location 1", out)
        self.assertIn("browser next: wellfound", out)
        rows = history.load(self.hist)
        status = {r["company"]: r["status"] for r in rows}
        self.assertEqual(status["Acme"], "shown")
        self.assertEqual(status["Eps"], "skipped")
        for c in ("Beta", "Gamma", "Delta", "Phi"):
            self.assertNotIn(c, status)  # cheap drops are not logged
        with open(self.out) as f:
            self.assertEqual(len(f.read().splitlines()), 1)

    def test_second_run_shows_nothing_new(self):
        self.run_scan()
        code, out = self.run_scan()
        self.assertFalse([l for l in out.splitlines() if re.match(r"\d+\. ", l)], out)

    def test_no_log(self):
        self.run_scan("--no-log")
        self.assertEqual(len(history.load(self.hist)), 1)

    def test_tracker_dump(self):
        dump = os.path.join(self.tmp.name, "tracker.json")
        with open(dump, "w") as f:
            json.dump({"values": [["Company", "Role", "Job Link"], ["Acme", "Backend Engineer", "https://jobs.example.com/acme/1"]]}, f)
        code, out = self.run_scan("--tracker-dump", dump, "--no-log")
        self.assertIn("1 in tracker", out)
        self.assertFalse([l for l in out.splitlines() if re.match(r"\d+\. ", l)])

    def test_browser_only_portal_falls_back(self):
        code, out = self.run_scan("--portal", "wellfound")
        self.assertEqual(code, 3)
        self.assertIn("FALLBACK browser · wellfound", out)
        self.assertIn("open: https://wellfound.com/role/r/backend-engineer", out)

    def test_failing_portal_falls_back(self):
        def boom(cfg, t):
            raise OSError("blocked")
        code, out = self.run_scan("--portal", "himalayas", feeds={"himalayas": boom})
        self.assertEqual(code, 3)
        self.assertIn("FALLBACK browser · himalayas", out)

    def test_failed_feed_listed_for_browser(self):
        def boom(cfg, t):
            raise OSError("blocked")
        self.cfg["scan"]["feeds"] = ["fake", "linkedin"]
        code, out = self.run_scan(feeds={"fake": lambda c, t: feed_jobs(), "linkedin": boom})
        self.assertIn("browser next: linkedin, wellfound", out)

    def test_unreachable_ats_is_skipped(self):
        calls = {"n": 0}

        def boom(slug, name, t, url=None):
            calls["n"] += 1
            raise OSError("proxy refused")
        boards = [("recruitee", f"c{i}", f"C{i}", "") for i in range(60)]
        self.cfg["scan"]["concurrency"] = 1
        with mock.patch.dict(scan.BOARDS, {"recruitee": boom}), mock.patch.object(scan, "load_boards", return_value=boards):
            code, out = self.run_scan("--boards", "targets", "--no-log", feeds={})
        self.assertLess(calls["n"], 60)
        self.assertIn("recruitee: host unreachable from here", out)

    def test_import(self):
        imp = os.path.join(self.tmp.name, "import.jsonl")
        with open(imp, "w") as f:
            f.write(json.dumps({"company": "Wf Co", "title": "Senior Backend Engineer", "location": "Remote - Worldwide",
                                "link": "https://wellfound.com/jobs/123?utm_source=x", "posted": RECENT, "description": GOOD_DESC}) + "\n")
            f.write(json.dumps({"company": "US Co", "title": "Backend Engineer", "location": "United States",
                                "link": "https://wellfound.com/jobs/456", "posted": RECENT}) + "\n")
        code, out = self.run_scan("--import", imp, "--source", "Wellfound")
        self.assertEqual(code, 0, out)
        self.assertIn("Wf Co — Senior Backend Engineer", out)
        self.assertNotIn("US Co", "\n".join(l for l in out.splitlines() if re.match(r"\d+\. ", l)))
        self.assertEqual({r["company"]: r["source"] for r in history.load(self.hist)}.get("Wf Co"), "Wellfound")


class AtsBoardsTest(unittest.TestCase):
    def test_workable(self):
        d = {"name": "Acme", "jobs": [{"title": "Backend Engineer", "telecommuting": True, "employment_type": "Full-time",
                                       "published_on": "2026-12-18", "url": "https://apply.workable.com/j/ABC",
                                       "locations": [{"city": "Paris", "country": "France"}], "description": "<p>PHP</p>"}]}
        with mock.patch.object(scan, "get", return_value=d):
            j = scan.board_workable("acme", "Acme", 5)[0]
        self.assertEqual(j["location"], "Remote, Paris, France")
        self.assertEqual(j["link"], "https://apply.workable.com/j/ABC")
        self.assertEqual(j["posted"], dt.date(2026, 12, 18))

    def test_smartrecruiters_and_detail(self):
        listing = {"content": [{"id": "123", "name": "Backend Engineer", "releasedDate": "2026-12-18T10:00:00.000Z",
                                "location": {"remote": True, "fullLocation": "Dhaka, Bangladesh"},
                                "typeOfEmployment": {"label": "Full-time"}}]}
        detail = {"jobAd": {"sections": {"qualifications": {"title": "Requirements", "text": "<li>PHP</li>"}}}}
        with mock.patch.object(scan, "get", side_effect=lambda url, *a, **k: detail if url.endswith("/123") else listing):
            j = scan.board_smartrecruiters("acme", "Acme", 5)[0]
            self.assertEqual(j["link"], "https://jobs.smartrecruiters.com/acme/123")
            self.assertIn("Requirements", scan.greenhouse_detail(j, 5)["description"])

    def test_recruitee(self):
        d = {"offers": [{"title": "Backend Engineer", "remote": True, "location": "Berlin", "status": "published",
                         "published_at": "2026-12-18 10:00:00 UTC", "careers_url": "https://acme.recruitee.com/o/be",
                         "description": "x", "requirements": "PHP"},
                        {"title": "Old", "status": "closed"}]}
        with mock.patch.object(scan, "get", return_value=d):
            jobs = scan.board_recruitee("acme", "Acme", 5)
        self.assertEqual(len(jobs), 1)
        self.assertIn("PHP", jobs[0]["description"])

    def test_personio_xml(self):
        xml = """<?xml version="1.0"?><workzag-jobs><position><id>42</id><office>Berlin</office>
<name>Backend Engineer</name><employmentType>permanent</employmentType><createdAt>2026-12-18T10:00:00+00:00</createdAt>
<jobDescriptions><jobDescription><name>Requirements</name><value><![CDATA[<li>PHP</li>]]></value></jobDescription></jobDescriptions>
</position></workzag-jobs>"""
        with mock.patch.object(scan, "get", return_value=xml) as g:
            j = scan.board_personio("acme", "Acme", 5, "https://acme.jobs.personio.com")[0]
        self.assertIn("acme.jobs.personio.com/xml", g.call_args[0][0])
        self.assertEqual(j["link"], "https://acme.jobs.personio.com/job/42")
        self.assertIn("PHP", j["description"])

    def test_boards_file_has_all_ats(self):
        import csv as _csv
        with open(config.path("data/boards.tsv"), encoding="utf-8") as f:
            ats = {r["ats"] for r in _csv.DictReader(f, delimiter="\t")}
        self.assertTrue(ats <= set(scan.BOARDS), ats - set(scan.BOARDS))


@unittest.skipUnless(os.environ.get("JOB_SEARCH_LIVE"), "set JOB_SEARCH_LIVE=1 to run live network checks")
class LiveWorkflowTest(unittest.TestCase):
    """Runs the real scan with the real SKILL.md config against live sources.

    Writes nothing to the real history (uses a temp copy) and checks that every
    source answers and the output has the expected shape.
    """

    def test_full_workflow(self):
        with tempfile.TemporaryDirectory() as tmp:
            hist = os.path.join(tmp, "history.csv")
            real = config.path((config.load().get("history") or {}).get("shared_file") or "")
            if real and os.path.exists(real):
                with open(real, encoding="utf-8") as src, open(hist, "w", encoding="utf-8") as dst:
                    dst.write(src.read())
            p = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "scan.py"), "--history", hist,
                                "--out", os.path.join(tmp, "c.jsonl"), "--limit", "5"],
                               capture_output=True, text=True, timeout=600)
            out = p.stdout
            print("\n" + out)
            self.assertEqual(p.returncode, 0, p.stderr)
            head = out.splitlines()[0]
            self.assertRegex(head, r"^\d+ fetched · \d+ title match")
            self.assertGreater(int(head.split()[0]), 100, "sources returned almost nothing")
            for line in out.splitlines():
                if re.match(r"\d+\. ", line):
                    self.assertRegex(line, r"^\d+\. (Apply|Apply after tailoring|Check manually) · (Confirmed|Unclear) · .+ · https?://")
            errs = next((l for l in out.splitlines() if l.startswith("errors:")), "")
            self.assertNotIn("himalayas", errs)
            self.assertNotIn("remoteok", errs)

    def test_match_url(self):
        p = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "match.py"), "--url",
                            "https://jobs.ashbyhq.com/resend"], capture_output=True, text=True, timeout=60)
        self.assertIn(p.returncode, (0, 1))


if __name__ == "__main__":
    unittest.main()
