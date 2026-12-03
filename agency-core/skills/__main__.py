"""CLI:  python3 -m skills <list|search|info|run|selftest|index> ..."""
import json
import re
import sys
from pathlib import Path

from . import core, load_all

ROOT = Path(__file__).resolve().parent.parent


def entry(s):
    return {"id": s.id, "category": s.category, "title": s.title, "description": s.description, "tags": sorted(set(s.tags)), "inputs": s.inputs, "kind": s.kind}


def build_index():
    reg = load_all()
    items = [entry(s) for s in reg.values()]
    cats = {}
    for i in items:
        cats[i["category"]] = cats.get(i["category"], 0) + 1
    (ROOT / "skills" / "index.json").write_text(json.dumps({"total": len(items), "categories": cats, "skills": items}, separators=(",", ":")) + "\n", encoding="utf-8")
    return len(items)


def search(q, limit=25):
    reg = load_all()
    words = [w for w in re.split(r"\W+", q.lower()) if w]
    scored = []
    for s in reg.values():
        hay = (s.id + " " + s.title + " " + s.description + " " + " ".join(s.tags)).lower()
        sc = sum((3 if w in s.id else 1) for w in words if w in hay)
        if sc and all(w in hay for w in words):
            scored.append((-sc, s.id, s))
    return [x[2] for x in sorted(scored)[:limit]]


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    cmd, rest = argv[0], argv[1:]
    reg = load_all()
    if cmd == "list":
        cat = rest[0] if rest else None
        if not cat:
            c = {}
            for s in reg.values():
                c[s.category] = c.get(s.category, 0) + 1
            for k, v in sorted(c.items()):
                print("%-28s %5d" % (k, v))
            print("%-28s %5d" % ("TOTAL", len(reg)))
        else:
            for s in reg.values():
                if s.category == cat or s.category.startswith(cat):
                    print("%-45s %s" % (s.id, s.title))
        return 0
    if cmd == "search":
        for s in search(" ".join(rest)):
            print("%-45s %s" % (s.id, s.title))
        return 0
    if cmd == "info":
        s = reg[rest[0]]
        print(json.dumps(entry(s), indent=2))
        return 0
    if cmd == "run":
        if not rest or rest[0] not in reg:
            print("unknown skill; try: python3 -m skills search <words>")
            return 2
        sid, text, args, i = rest[0], "", {}, 1
        while i < len(rest):
            if rest[i] == "--arg" and i + 1 < len(rest):
                k, _, v = rest[i + 1].partition("=")
                args[k] = v
                i += 2
            elif rest[i] == "--file" and i + 1 < len(rest):
                text = Path(rest[i + 1]).read_text(encoding="utf-8", errors="replace")
                i += 2
            elif rest[i] == "-":
                text = sys.stdin.read()
                i += 1
            else:
                text = rest[i]
                i += 1
        try:
            print(core.run(sid, text, args))
            return 0
        except Exception as e:  # noqa
            print("error: %s: %s" % (type(e).__name__, e), file=sys.stderr)
            return 1
    if cmd == "selftest":
        cat = rest[0] if rest else None
        p, sk, fails = core.selftest(category=cat)
        print("skills: %d | passed: %d | skipped: %d | failed: %d" % (len(reg), p, sk, len(fails)))
        for sid, why in fails[:50]:
            print("FAIL %s: %s" % (sid, why))
        return 1 if fails else 0
    if cmd == "index":
        print("indexed %d skills" % build_index())
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
