"""Public, key-free data sources for idea scouting (used when the model has no web tools)."""
from __future__ import annotations

import json
import time
import urllib.request

UA = {"User-Agent": "autonomous-software-agency/1.0 (public data reader)"}


def _get(url, timeout=15):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
            return json.loads(r.read(600_000).decode("utf-8", "ignore"))
    except Exception:
        return None


def hacker_news(n=25):
    d = _get("https://hn.algolia.com/api/v1/search_by_date?tags=show_hn&hitsPerPage=%d" % n)
    return [{"title": h.get("title"), "points": h.get("points"), "comments": h.get("num_comments"), "url": "https://news.ycombinator.com/item?id=%s" % h.get("objectID")} for h in (d or {}).get("hits", [])]


def github_new_repos(n=25):
    since = time.strftime("%Y-%m-%d", time.gmtime(time.time() - 7 * 86400))
    d = _get("https://api.github.com/search/repositories?q=created:%%3E%s&sort=stars&order=desc&per_page=%d" % (since, n))
    return [{"name": r["full_name"], "stars": r["stargazers_count"], "description": r.get("description"), "language": r.get("language"), "url": r["html_url"]} for r in (d or {}).get("items", [])]


def gather(kind: str):
    if "hacker" in kind.lower():
        return {"source": "Hacker News Show HN (latest)", "items": hacker_news()}
    if "github" in kind.lower():
        return {"source": "GitHub repositories created this week by stars", "items": github_new_repos()}
    return {"source": "Hacker News + GitHub", "items": hacker_news(12) + github_new_repos(12)}
