"""Skill registry. A skill is only registered if it ships with at least one self-test."""
from __future__ import annotations

import re
import traceback
from dataclasses import dataclass, field

REGISTRY = {}


class Skip(Exception):
    """Raised by a skill when the environment cannot run it (e.g. no tz database)."""


@dataclass
class Skill:
    id: str
    category: str
    title: str
    description: str
    fn: object
    tests: list
    tags: list = field(default_factory=list)
    inputs: str = "text"
    kind: str = "deterministic"


def skill(id, category, title, description, fn, tests, tags=(), inputs="text", kind="deterministic"):
    assert re.fullmatch(r"[a-z0-9][a-z0-9.\-]*", id), "bad skill id " + id
    assert id not in REGISTRY, "duplicate skill " + id
    assert tests, "skill %s needs a self-test" % id
    REGISTRY[id] = Skill(id, category, title, description, fn, list(tests), list(tags) + [category], inputs, kind)


def T(inp, expect=None, mode="eq", check=None, **args):
    """Test case. mode: eq | contains | regex | check."""
    if check is not None:
        mode = "check"
    return {"input": inp, "args": args, "expect": expect, "mode": mode, "check": check}


def run(id, text="", args=None):
    return str(REGISTRY[id].fn(text, dict(args or {})))


def _ok(t, out):
    m = t["mode"]
    if m == "eq":
        return out == t["expect"]
    if m == "contains":
        return t["expect"] in out
    if m == "regex":
        return re.search(t["expect"], out) is not None
    return bool(t["check"](out))


def selftest(ids=None, category=None):
    """Return (passed, skipped, failures[(id, why)])."""
    passed, skipped, fails = 0, 0, []
    for s in REGISTRY.values():
        if (ids and s.id not in ids) or (category and s.category != category):
            continue
        try:
            for t in s.tests:
                out = str(s.fn(t["input"], dict(t["args"])))
                if not _ok(t, out):
                    fails.append((s.id, "input=%r expected(%s)=%r got=%r" % (t["input"][:60], t["mode"], t["expect"], out[:120])))
                    break
            else:
                passed += 1
        except Skip:
            skipped += 1
        except Exception as e:  # noqa
            fails.append((s.id, "%s: %s" % (type(e).__name__, e)))
    return passed, skipped, fails


def nums(text):
    return [float(x) for x in re.findall(r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", text)]


def fmt(x):
    if x == int(x) and abs(x) < 1e15:
        return str(int(x))
    return format(x, ".8g")
