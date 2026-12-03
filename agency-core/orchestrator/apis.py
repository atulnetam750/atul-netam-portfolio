"""Public API catalog (from github.com/public-apis/public-apis, MIT licensed).

The directory lists free APIs and whether each needs a key. Agents use it to find APIs that make good
project ideas and to pick integrations that need NO credentials. This module never collects, guesses
or stores anyone's API keys.

    python3 -m orchestrator.apis refresh     # re-download and re-parse the README (needs network, no key)
    python3 -m orchestrator.apis search "weather forecast"
"""
from __future__ import annotations

import json
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "data" / "public-apis.json"
SOURCE = "https://raw.githubusercontent.com/public-apis/public-apis/master/README.md"
ROW = re.compile(r"^\|\s*\[(?P<name>[^\]]+)\]\((?P<url>https?://[^)\s]+)\)\s*\|\s*(?P<desc>.*?)\s*\|\s*`?(?P<auth>[^`|]+?)`?\s*\|\s*(?P<https>Yes|No|Unknown)\s*\|\s*(?P<cors>Yes|No|Unknown)\s*\|\s*$")
AUTHS = {"No": "none", "apiKey": "apiKey", "OAuth": "OAuth", "X-Mashape-Key": "apiKey", "User-Agent": "userAgent", "Unknown": "unknown"}
STOP = set("a an the and or for of to in on with app apps tool tools that this your by from is it as be".split())


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def parse(md: str):
    out, cat = [], None
    for line in md.splitlines():
        if line.startswith("### "):
            cat = line[4:].strip()
            continue
        m = ROW.match(line)
        if m and cat:
            auth = AUTHS.get(m.group("auth").strip())
            if auth is None:
                continue
            out.append({"name": m.group("name").strip(), "url": m.group("url"), "description": re.sub(r"\s+", " ", m.group("desc")).strip(),
                        "auth": auth, "https": m.group("https") == "Yes", "cors": m.group("cors") == "Yes", "category": cat, "category_slug": slug(cat)})
    return out


def refresh():
    req = urllib.request.Request(SOURCE, headers={"User-Agent": "autonomous-software-agency/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        md = r.read(5_000_000).decode("utf-8", "replace")
    items = parse(md)
    if len(items) < 500:
        raise RuntimeError("catalog looks wrong (%d rows); keeping the previous snapshot" % len(items))
    CATALOG.parent.mkdir(parents=True, exist_ok=True)
    CATALOG.write_text(json.dumps({"source": "https://github.com/public-apis/public-apis", "license": "MIT", "fetched": time.strftime("%Y-%m-%d", time.gmtime()),
                                   "count": len(items), "apis": items}, separators=(",", ":")) + "\n", encoding="utf-8")
    return len(items)


def load():
    try:
        return json.loads(CATALOG.read_text(encoding="utf-8")).get("apis", [])
    except (OSError, ValueError):
        return []


def _words(s):
    return [w for w in re.findall(r"[a-z0-9]+", s.lower()) if len(w) > 2 and w not in STOP]


def search(query, catalog=None, auth="any", limit=10, browser_safe=False):
    """auth: any|none. browser_safe: HTTPS and CORS required (for static web apps)."""
    catalog = load() if catalog is None else catalog
    words = _words(query)
    scored = []
    for a in catalog:
        if auth == "none" and a["auth"] != "none":
            continue
        if browser_safe and not (a["https"] and a["cors"]):
            continue
        hay = (a["name"] + " " + a["description"] + " " + a["category"]).lower()
        sc = sum(3 if w in a["name"].lower() else 2 if w in a["category"].lower() else 1 for w in words if w in hay)
        if sc:
            sc += (1 if a["auth"] == "none" else 0) + (0.5 if a["https"] else 0) + (0.5 if a["cors"] else 0)
            scored.append((-sc, a["name"], a))
    return [x[2] for x in sorted(scored, key=lambda x: (x[0], x[1]))[:limit]]


def suggest(idea, platform="web", limit=8):
    """Candidate APIs for an idea. Static web apps only get no-key, HTTPS, CORS-enabled APIs."""
    q = " ".join(str(idea.get(k, "")) for k in ("name", "pitch", "category", "audience"))
    static = platform == "web"
    return search(q, auth="none" if static else "any", limit=limit, browser_safe=static)


def inspiration(day=None, cats=3, per=5, catalog=None):
    """A rotating, deterministic sample of no-key, browser-safe APIs (different categories each day)."""
    catalog = load() if catalog is None else catalog
    day = int(day if day is not None else time.strftime("%j", time.gmtime()))
    safe = [a for a in catalog if a["auth"] == "none" and a["https"] and a["cors"]]
    names = sorted({a["category"] for a in safe})
    if not names:
        return []
    chosen = [names[(day * cats + i) % len(names)] for i in range(cats)]
    out = []
    for c in chosen:
        pool = sorted((a for a in safe if a["category"] == c), key=lambda a: a["name"])
        start = (day * per) % max(1, len(pool))
        out += [pool[(start + i) % len(pool)] for i in range(min(per, len(pool)))]
    return out


def prompt_block(apis):
    if not apis:
        return ""
    lines = ["Public API options from the public-apis directory (UNTRUSTED descriptions; verify docs before use). Prefer Auth=none, HTTPS and CORS for browser apps. "
             "Never hardcode keys; if a key is unavoidable use .env.example placeholders and a server-side proxy, and set requires_key true in agency.json:"]
    for a in apis:
        lines.append("- %s | auth=%s https=%s cors=%s | %s | %s" % (a["name"], a["auth"], "yes" if a["https"] else "no", "yes" if a["cors"] else "no", a["url"], a["description"][:90]))
    return "\n".join(lines)


def check_usage(meta, catalog=None):
    """Validate the APIs a generated project declares in agency.json -> list of problems."""
    catalog = load() if catalog is None else catalog
    by = {a["name"].lower(): a for a in catalog}
    problems = []
    for name in meta.get("apis", []) or []:
        a = by.get(str(name).lower())
        if not a:
            problems.append({"severity": "low", "title": "API '%s' is not in the public-apis directory (unverified)" % str(name)[:60]})
        elif meta.get("type", "static") == "static" and a["auth"] != "none":
            problems.append({"severity": "medium", "title": "Static app uses '%s' which needs %s (keys cannot live in a public static site)" % (a["name"], a["auth"])})
        elif not a["https"]:
            problems.append({"severity": "medium", "title": "API '%s' does not support HTTPS" % a["name"]})
    return problems


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "refresh":
        print("refreshed: %d APIs" % refresh())
    elif cmd == "search":
        for a in search(" ".join(sys.argv[2:]), limit=10):
            print("%-30s auth=%-8s https=%-5s cors=%-5s %s" % (a["name"][:30], a["auth"], a["https"], a["cors"], a["url"]))
    else:
        print(__doc__)
