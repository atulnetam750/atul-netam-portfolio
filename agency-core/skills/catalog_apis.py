"""Skills over the public-apis directory snapshot (data/public-apis.json). Network-free."""
import json
from pathlib import Path

from .core import T, skill

ROOT = Path(__file__).resolve().parent.parent
try:
    APIS = json.loads((ROOT / "data" / "public-apis.json").read_text(encoding="utf-8"))["apis"]
except (OSError, ValueError, KeyError):
    APIS = []


def fmt(a):
    return "%s | auth=%s https=%s cors=%s | %s | %s" % (a["name"], a["auth"], "yes" if a["https"] else "no", "yes" if a["cors"] else "no", a["url"], a["description"][:100])


if APIS:
    from orchestrator import apis as A
    cats = {}
    for a in APIS:
        cats.setdefault(a["category_slug"], []).append(a)
    for cslug, items in cats.items():
        first = sorted(items, key=lambda x: x["name"])[0]
        label = items[0]["category"]

        def fn(t, args, items=items):
            sel = [a for a in sorted(items, key=lambda x: x["name"]) if args.get("auth", "any") != "none" or a["auth"] == "none"]
            if args.get("safe") == "1":
                sel = [a for a in sel if a["auth"] == "none" and a["https"] and a["cors"]]
            q = t.strip().lower()
            if q:
                sel = [a for a in sel if q in (a["name"] + " " + a["description"]).lower()]
            return "\n".join(fmt(a) for a in sel[:int(args.get("limit", 40))]) or "no matches"
        skill("api-" + cslug, "public-apis", "Public APIs: " + label, "List %d public APIs in '%s' (args: auth=none, safe=1 for no-key+HTTPS+CORS, limit). Input optional filter text." % (len(items), label), fn,
              [T("", first["name"], mode="contains", limit="500")], ["api", "public-apis", cslug], inputs="optional filter text")
    skill("api-search", "public-apis", "Search the public API directory", "Search %d APIs by words (args: auth=none, safe=1)." % len(APIS),
          lambda t, a: "\n".join(fmt(x) for x in A.search(t, catalog=APIS, auth=a.get("auth", "any"), browser_safe=a.get("safe") == "1", limit=int(a.get("limit", 10)))) or "no matches",
          [T("weather", "", mode="check", check=lambda o: "weather" in o.lower()), T("weather", "", mode="check", check=lambda o: all("auth=none" in l for l in o.splitlines()), auth="none")], ["api", "search"], inputs="search words")
    skill("api-categories", "public-apis", "List API categories", "Categories with counts.", lambda t, a: "\n".join("%s (%d)" % (v[0]["category"], len(v)) for v in cats.values()),
          [T("", "Weather", mode="contains")], ["api", "categories"], inputs="none")
    skill("api-info", "public-apis", "Details for one API by exact name", "Name, auth, HTTPS, CORS, URL.", lambda t, a: "\n".join(fmt(x) for x in APIS if x["name"].lower() == t.strip().lower()) or "not found",
          [T(APIS[0]["name"], APIS[0]["url"], mode="contains"), T("zzz-not-an-api", "not found")], ["api", "info"], inputs="API name")
    skill("api-no-key-safe-for-web", "public-apis", "No-key, HTTPS, CORS-enabled APIs (safe for static web apps)", "Count and a sample.",
          lambda t, a: "%d APIs\n%s" % (len([x for x in APIS if x["auth"] == "none" and x["https"] and x["cors"]]), "\n".join(fmt(x) for x in [x for x in APIS if x["auth"] == "none" and x["https"] and x["cors"]][:int(a.get("limit", 10))])),
          [T("", "APIs", mode="contains")], ["api", "no-key"], inputs="none")
