#!/usr/bin/env python3
"""Score a job description against the resume, in code, without the model.

Usage:
  match.py [--resume FILE] < job.txt          one pasted job description
  match.py --url URL                          fetch one ATS job and score it

Prints:
  verdict: Apply | Apply after tailoring | Low fit | Check manually
  must-haves: X of Y covered
  gaps: ...           (must-haves not in the resume; "never" = listed under Not experienced)
  nice-to-have: ...
  flags: degree, contract, region, years N+

Matching is keyword-based: it finds known tech terms in the posting's
requirements section and looks for the same terms in the resume. Use it to
rank and to drop clear misfits; the model still reads the top postings.
"""
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config  # noqa: E402

# canonical term -> regex alternatives. Patterns starting with "(?-i)" are case-sensitive.
TERMS = {
    "PHP": r"\bphp\b", "Laravel": r"\blaravel\b", "Symfony": r"\bsymfony\b", "Livewire": r"\blivewire\b",
    "JavaScript": r"\bjavascript\b|\bjs\b|\becmascript\b", "TypeScript": r"\btypescript\b|\bts\b",
    "Node.js": r"\bnode\.?js\b|(?-i:\bNode\b)", "Express": r"\bexpress(?:\.js)?\b(?=.{0,40}(node|api|server|framework))|\bexpressjs\b",
    "Fastify": r"\bfastify\b", "NestJS": r"\bnest\.?js\b", "Deno": r"\bdeno\b", "Bun": r"(?-i:\bBun\b)",
    "React": r"\breact(?:\.js)?\b(?!\s*native)", "Next.js": r"\bnext\.?js\b", "Vue": r"\bvue(?:\.js)?\b", "Nuxt": r"\bnuxt\b",
    "Angular": r"\bangular\b", "Svelte": r"\bsvelte(?:kit)?\b", "Tailwind CSS": r"\btailwind\b", "HTML/CSS": r"\bhtml5?\b|\bcss3?\b",
    "Python": r"\bpython\b", "Django": r"\bdjango\b", "Flask": r"\bflask\b", "FastAPI": r"\bfastapi\b",
    "Go": r"\bgolang\b|(?-i:\bGo\b)", "Ruby": r"\bruby\b", "Rails": r"\brails\b|\bror\b", "Java": r"\bjava\b(?!script)",
    "Spring": r"\bspring\s*boot\b|\bspring\b(?=.{0,20}(framework|java|boot))", "Kotlin": r"\bkotlin\b", "Scala": r"\bscala\b",
    "Elixir": r"\belixir\b|\bphoenix\b", "Rust": r"\brust\b", "C#/.NET": r"\bc#|\.net\b|\bdotnet\b|\basp\.net\b",
    "C++": r"\bc\+\+", "Swift": r"\bswift\b", "React Native": r"\breact\s*native\b", "Flutter": r"\bflutter\b",
    "SQL": r"\bsql\b", "MySQL": r"\bmysql\b|\bmariadb\b", "PostgreSQL": r"\bpostgres(?:ql)?\b", "Redis": r"\bredis\b",
    "MongoDB": r"\bmongo(?:db)?\b", "DynamoDB": r"\bdynamo(?:db)?\b", "Elasticsearch": r"\belastic\s*search\b|\bopensearch\b",
    "ClickHouse": r"\bclickhouse\b", "SQLite": r"\bsqlite\b", "Cassandra": r"\bcassandra\b", "Snowflake": r"\bsnowflake\b",
    "Kafka": r"\bkafka\b", "RabbitMQ": r"\brabbitmq\b", "SQS": r"\bsqs\b", "Queues": r"\bqueues?\b|\bjob queues?\b|\bbackground jobs?\b",
    "REST": r"(?-i:\bREST\b)|\brestful\b|\brest api", "GraphQL": r"\bgraphql\b", "gRPC": r"\bgrpc\b", "WebSockets": r"\bwebsockets?\b",
    "Microservices": r"\bmicro-?services?\b", "Event-driven": r"\bevent[- ]driven\b", "Multi-tenancy": r"\bmulti-?tenan",
    "Distributed systems": r"\bdistributed systems?\b", "System design": r"\bsystem design\b",
    "AWS": r"\baws\b|\bamazon web services\b|\bec2\b|\blambda\b", "GCP": r"\bgcp\b|\bgoogle cloud\b", "Azure": r"\bazure\b",
    "Docker": r"\bdocker\b|\bcontainers?\b", "Kubernetes": r"\bkubernetes\b|\bk8s\b", "Terraform": r"\bterraform\b",
    "CDK": r"\bcdk\b", "Linux": r"\blinux\b", "CI/CD": r"\bci/?cd\b|\bcontinuous (integration|delivery)\b|\bgithub actions\b",
    "Serverless": r"\bserverless\b", "Cloudflare Workers": r"\bcloudflare workers?\b",
    "Testing": r"\bunit tests?\b|\bintegration tests?\b|\btest-driven\b|\btdd\b|\bautomated tests?\b",
    "PHPUnit": r"\bphpunit\b|\bpest\b", "Jest/Vitest": r"\bjest\b|\bvitest\b", "Playwright": r"\bplaywright\b|\bcypress\b",
    "Auth": r"\bauthenticat|\bauthoriz|\boauth\b|\bsso\b|\brbac\b|\bjwt\b", "Security": r"\bowasp\b|\bapplication security\b",
    "LLM/AI": r"\bllms?\b|\bopenai\b|\bgenerative ai\b|\bgen ?ai\b|\bai agents?\b|\brag\b", "Machine learning": r"\bmachine learning\b|\bpytorch\b|\btensorflow\b",
    "Stripe/Payments": r"\bstripe\b|\bpayments?\b", "Twilio": r"\btwilio\b", "Firebase": r"\bfirebase\b",
    "Observability": r"\bobservability\b|\bdatadog\b|\bprometheus\b|\bgrafana\b|\bopentelemetry\b",
    "Crypto/Web3": r"\bblockchain\b|\bweb3\b|\bsolidity\b|\bcrypto(?:currency)?\b|\bdefi\b", "Zoom Apps": r"\bzoom apps?\b",
    "WordPress": r"\bwordpress\b", "Shopify": r"\bshopify\b",
}
_RX = {k: re.compile(v, re.I) for k, v in TERMS.items()}

REQ_HEAD = r"(requirements|qualifications|what you(?:'|’)?ll need|what we(?:'|’)?re looking for|you have|you(?:'|’)?ll have|must[- ]haves?|about you|who you are|skills|experience|you bring|you should have|ideal candidate)"
NICE_HEAD = r"(nice[- ]to[- ]haves?|bonus|preferred|plus(?:es)?|great if|it(?:'|’)?s a plus|extra credit|good to have)"
STOP_HEAD = r"(benefits|perks|what we offer|compensation|salary|about us|about the company|our values|how to apply|interview process|why join|equal opportunity|location)"

DEGREE = re.compile(r"\b(bachelor'?s?|master'?s?|b\.?s\.?c?|m\.?s\.?c?|ph\.?d|degree)\b[^.\n]{0,80}\b(computer science|engineering|related field|cs\b|technical field|required)", re.I)
DEGREE_OK = re.compile(r"or equivalent|equivalent (practical |work )?experience|degree (is )?not required|no degree", re.I)
CONTRACT = re.compile(r"\b(contract(?:or)? (role|position|basis)|freelance|part[- ]time|1099|b2b contract|fixed[- ]term|temporary)\b", re.I)
REGION = re.compile(r"(must|need to|required to|should) (be )?(based|located|reside|residing|live)\s+(in|within)\s+([A-Z][\w .,&-]{2,40})|"
                    r"\b(us|u\.s\.|usa|uk|eu|canada|europe|emea|latam|americas)[- ](based|only|residents?|citizens?)\b|"
                    r"\b(authori[sz]ed|eligible|right) to work in (the )?([A-Z][\w .]{2,30})|"
                    r"\bsecurity clearance\b|\bwork authori[sz]ation\b", re.I)
YEARS = re.compile(r"(\d{1,2})\s*\+?\s*(?:-\s*\d+\s*)?(?:years|yrs)\b", re.I)


def plain(text):
    text = text or ""
    if "&lt;" in text[:2000]:  # Greenhouse returns escaped HTML
        text = html.unescape(text)
    text = re.sub(r"<(br|/p|/li|/h\d|/div)[^>]*>", "\n", text or "", flags=re.I)
    text = re.sub(r"<li[^>]*>", "\n- ", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    return re.sub(r"[ \t\xa0]+", " ", text)


def terms_in(text):
    return {k for k, rx in _RX.items() if rx.search(text)}


def sections(desc):
    """Split a description into (must, nice) text by headings."""
    lines = plain(desc).splitlines()
    must, nice, mode, found = [], [], None, False
    for ln in lines:
        s = ln.strip()
        head = s if len(s) < 70 and not s.startswith("- ") else ""
        if head and re.search(NICE_HEAD, head, re.I):
            mode = "nice"; found = True; continue
        if head and re.search(REQ_HEAD, head, re.I):
            mode = "must"; found = True; continue
        if head and re.search(STOP_HEAD, head, re.I) and mode:
            mode = None; continue
        if mode == "must":
            (nice if re.search(r"\b(nice to have|bonus|a plus|preferred)\b", s, re.I) else must).append(s)
        elif mode == "nice":
            nice.append(s)
    if not found or not " ".join(must).strip():
        text = plain(desc)
        return text, " ".join(nice)
    return "\n".join(must), "\n".join(nice)


_RESUME = {}


def resume_profile(resume_path):
    if resume_path in _RESUME:
        return _RESUME[resume_path]
    with open(resume_path, encoding="utf-8") as f:
        text = f.read()
    never_txt = ""
    m = re.search(r"^##\s*Not experienced.*?$(.*?)(?=^## |\Z)", text, re.S | re.M | re.I)
    if m:
        never_txt = m.group(1)
        text = text.replace(m.group(0), "")
    have = terms_in(text)
    never = terms_in(never_txt) - have
    _RESUME[resume_path] = (have, never)
    return have, never


def score(desc, cfg, resume_path=None):
    resume_path = resume_path or config.path(cfg.get("resume"))
    have, never = resume_profile(resume_path)
    must_txt, nice_txt = sections(desc)
    must = terms_in(must_txt)
    nice = terms_in(nice_txt) - must
    covered = must & have
    gaps = sorted(must - have)
    full = plain(desc)
    flags = []
    exc = cfg.get("exclude") or {}
    if exc.get("degree_required") and DEGREE.search(full) and not DEGREE_OK.search(full):
        flags.append("degree")
    if CONTRACT.search(full):
        flags.append("contract")
    m = REGION.search(full)
    if m:
        flags.append("region: " + re.sub(r"\s+", " ", m.group(0))[:60])
    yrs = [int(y) for y in YEARS.findall(must_txt) if 0 < int(y) < 20]
    want = cfg.get("experience_years")
    if yrs and want and max(yrs) > int(want):
        flags.append(f"years {max(yrs)}+")
    for kw in config.as_list(exc.get("keywords")):
        if re.search(r"\b" + re.escape(str(kw)) + r"\b", full, re.I):
            flags.append(f"excluded: {kw}")
    hard = [g for g in gaps if g in never]
    y = len(must)
    if y < 3:
        verdict = "Check manually"
    elif hard or "degree" in flags:
        verdict = "Low fit"
    elif y - len(covered) <= 1 and len(covered) * 2 >= y:
        verdict = "Apply"
    elif len(covered) * 2 >= y:
        verdict = "Apply after tailoring"
    else:
        verdict = "Low fit"
    if verdict == "Apply" and any(f.startswith("years") for f in flags):
        verdict = "Apply after tailoring"
    return {
        "verdict": verdict, "covered": len(covered), "total": y,
        "gaps": [g + (" (never)" if g in never else "") for g in gaps],
        "nice": sorted(nice & have), "nice_missing": sorted(nice - have), "flags": flags,
    }


def fmt(r):
    out = [f"verdict: {r['verdict']}", f"must-haves: {r['covered']} of {r['total']} covered"]
    if r["gaps"]:
        out.append("gaps: " + ", ".join(r["gaps"]))
    if r["nice_missing"]:
        out.append("nice-to-have missing: " + ", ".join(r["nice_missing"]))
    if r["flags"]:
        out.append("flags: " + "; ".join(r["flags"]))
    return "\n".join(out)


def main(argv):
    cfg = config.load()
    resume = None
    if "--resume" in argv:
        resume = argv[argv.index("--resume") + 1]
    if "--url" in argv:
        import scan
        job = scan.fetch_one(argv[argv.index("--url") + 1], cfg)
        if not job:
            sys.exit("could not read that job from its ATS API; paste the text instead")
        print(f"{job['company']} — {job['title']} | {job['location']}")
        desc = job["description"]
    else:
        desc = sys.stdin.read()
    print(fmt(score(desc, cfg, resume)))


if __name__ == "__main__":
    main(sys.argv)
