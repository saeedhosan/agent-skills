"""Load the job-search user config from the `## Configuration` block in SKILL.md.

The YAML block in SKILL.md is the single source of truth (job-setup edits it).
Uses PyYAML when installed, otherwise a small parser for the subset the block
uses: nested maps by indent, inline lists [a, b], "- item" lists, comments.
"""
import os
import re

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _scalar(v):
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1]
    low = v.lower()
    if low in ("true", "yes"):
        return True
    if low in ("false", "no"):
        return False
    if low in ("null", "~", ""):
        return None
    if re.fullmatch(r"-?\d+", v):
        return int(v)
    if re.fullmatch(r"-?\d+\.\d+", v):
        return float(v)
    return v


def _strip_comment(line):
    out, quote = [], None
    for i, ch in enumerate(line):
        if quote:
            if ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
        elif ch == "#" and (i == 0 or line[i - 1] in " \t"):
            break
        out.append(ch)
    return "".join(out).rstrip()


def _value(v):
    v = v.strip()
    if v.startswith("[") and v.endswith("]"):
        inner = v[1:-1].strip()
        return [_scalar(x) for x in inner.split(",")] if inner else []
    return _scalar(v)


def mini_yaml(text):
    lines = [(len(l) - len(l.lstrip(" ")), l.strip()) for l in map(_strip_comment, text.splitlines()) if l.strip()]
    pos = 0

    def block(indent):
        nonlocal pos
        if pos < len(lines) and lines[pos][1].startswith("- "):
            items = []
            while pos < len(lines) and lines[pos][0] == indent and lines[pos][1].startswith("- "):
                items.append(_value(lines[pos][1][2:]))
                pos += 1
            return items
        obj = {}
        while pos < len(lines) and lines[pos][0] == indent:
            key, _, rest = lines[pos][1].partition(":")
            pos += 1
            if rest.strip():
                obj[key.strip()] = _value(rest)
            elif pos < len(lines) and lines[pos][0] > indent:
                obj[key.strip()] = block(lines[pos][0])
            else:
                obj[key.strip()] = None
        return obj

    return block(lines[0][0]) if lines else {}


def load(skill_md=None):
    skill_md = skill_md or os.path.join(SKILL_DIR, "SKILL.md")
    with open(skill_md, encoding="utf-8") as f:
        text = f.read()
    m = re.search(r"## Configuration.*?```ya?ml\n(.*?)```", text, re.S)
    if not m:
        raise SystemExit(f"no ## Configuration yaml block in {skill_md}")
    try:
        import yaml  # type: ignore
        cfg = yaml.safe_load(m.group(1)) or {}
    except ImportError:
        cfg = mini_yaml(m.group(1))
    return cfg


def path(p):
    """Resolve a config path: absolute stays, relative is under the skill folder."""
    if not p:
        return p
    p = os.path.expanduser(str(p))
    return p if os.path.isabs(p) else os.path.join(SKILL_DIR, p)


def as_list(v):
    if v is None:
        return []
    return v if isinstance(v, list) else [v]
