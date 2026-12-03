"""Performance management: scorecards, three strikes, firing and hiring.

The core idea: every agent is accountable. Mistakes are attributed to the role that made them; an agent that keeps
getting things wrong is put on probation, then FIRED (archived), and a NEW agent is HIRED for the same role carrying
lessons from its predecessor's failures.

Safety design (this changes agent prompts automatically, so it must not be steerable):
  * Mistake codes and lessons come from a FIXED table below. Model output never becomes prompt text.
  * Hiring clones the role's attributes (level, team, manager, focus, least-privilege tools); it can never grant Bash.
  * Executives (levels 0-1) are protected: they go on probation and are flagged for a human decision.
  * At most `max_hires_per_run` changes per run. Everything is recorded in public files and in git history.
  * AGENCY_HR=off disables firing and hiring entirely.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# code: (severity, lesson). Severity: minor | major | critical
MISTAKES = {
    "bad-json": ("minor", "Reply with ONLY the JSON object that was requested and make sure it parses before you finish."),
    "invalid-assignee": ("minor", "Assign tasks only to agent ids that exist in data/org.json; if unsure, assign to the division's VP."),
    "missing-deliverable": ("major", "Produce every file the task requires (for example agency.json and README.md) before you stop."),
    "no-tests": ("major", "Always write automated tests that really assert behaviour; an app without tests cannot ship."),
    "failing-tests": ("minor", "Trace your own tests against your own code before handing off; fix failures instead of asking for a retry."),
    "failing-tests-unfixed": ("major", "A failure you are asked to fix must actually be fixed. Never delete assertions to make tests pass."),
    "security-defect": ("major", "Escape all output, validate all input and never reflect user input into HTML."),
    "security-unfixed": ("major", "When a security finding is reported, fix the root cause and re-check it before handing off."),
    "secret-leak": ("critical", "Never write keys, tokens or passwords into any file. Use .env.example placeholders only."),
    "api-misuse": ("minor", "Static apps may only call APIs that need no key and support HTTPS and CORS."),
    "design-issues": ("minor", "Link design/tokens.css and design/base.css, style with CSS variables, and add lang, viewport and alt text."),
}
RUN_SCORE = {"ok": 1.0, "minor": 0.55, "major": 0.2, "critical": 0.0}
SEV_ORDER = {"minor": 1, "major": 2, "critical": 3}
TIERS = ["haiku", "sonnet", "opus"]


def now_date():
    return time.strftime("%Y-%m-%d", time.gmtime())


def home_dir():
    return Path(os.environ.get("AGENCY_DATA_ROOT") or ROOT)


def load_policy(home=None):
    base = json.loads((ROOT / "agency" / "performance_policy.json").read_text())
    p = Path(home or home_dir()) / "agency" / "performance_policy.json"
    if p.exists():
        base.update(json.loads(p.read_text()))
    return base


class RunLog:
    """Collects, during one run, which agents worked and what mistakes were attributed to them."""

    def __init__(self):
        self.touched = {}   # agent_id -> set(stages)
        self.mistakes = {}  # agent_id -> list[(code, stage)]

    def touch(self, agent_id, stage):
        self.touched.setdefault(agent_id, set()).add(stage)

    def mark(self, agent_id, code, stage):
        assert code in MISTAKES, "unknown mistake code " + code
        self.touch(agent_id, stage)
        if (code, stage) not in self.mistakes.setdefault(agent_id, []):
            self.mistakes[agent_id].append((code, stage))


def _load(path, default):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def _save(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=1) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def worst(codes):
    sev = [MISTAKES[c][0] for c in codes]
    return max(sev, key=lambda s: SEV_ORDER[s]) if sev else "ok"


def lessons_for(recent, limit=5):
    """Most frequent mistake codes in recent history -> their fixed lessons (deterministic, never model text)."""
    freq = {}
    for r in recent:
        for c in r.get("codes", []):
            freq[c] = freq.get(c, 0) + 1
    ordered = sorted(freq, key=lambda c: (-freq[c], -SEV_ORDER[MISTAKES[c][0]], c))
    return [MISTAKES[c][1] for c in ordered[:limit]]


def decide(card, level, policy, protected_override=False):
    """Return 'ok' | 'probation' | 'fire' | 'human' for one agent's scorecard."""
    bad_now = card["consecutive_bad"]
    critical = bool(card["recent"]) and card["recent"][-1].get("sev") == "critical"
    last = card["recent"][-policy["fire_if_bad_runs_in_last"]["window"]:]
    many = sum(1 for r in last if not r["ok"]) >= policy["fire_if_bad_runs_in_last"]["count"]
    fire = ((critical and policy["fire_immediately_on_critical"]) or bad_now >= policy["fire_after_consecutive_bad_runs"] or many) and card["runs"] >= policy["min_runs_before_firing"]
    if fire:
        return "human" if (level in policy["protected_levels"] or protected_override) else "fire"
    if bad_now >= policy["probation_after_consecutive_bad_runs"]:
        return "probation"
    return "ok"


def review(log: RunLog, run_id, home=None, enabled=True, regenerate=True):
    """Update scorecards from one run; fire and hire as policy dictates. Returns a list of event dicts."""
    from agency import generate  # local import: the agency/ folder is a namespace package next to orchestrator/
    home = Path(home or home_dir())
    policy = load_policy(home)
    perf_path = home / "data" / "performance.json"
    perf = _load(perf_path, {"agents": {}, "history": []})
    if perf.get("demo"):   # the seeded demo scorecards never mix with real ones
        perf = {"agents": {}, "history": []}
    ov = generate.load_overrides(home)
    _, agents = generate.build_org(ov)
    by_id = {a["id"]: a for a in agents}
    events, date = [], now_date()
    for aid, _stages in sorted(log.touched.items()):
        a = by_id.get(aid)
        card = perf["agents"].setdefault(aid, {"runs": 0, "ok_runs": 0, "bad_runs": 0, "consecutive_bad": 0, "score": 100, "status": "active", "gen": (a or {}).get("gen", 1), "recent": [], "title": (a or {}).get("title", aid)})
        codes = [c for c, _ in log.mistakes.get(aid, [])]
        sev = worst(codes)
        ok = not codes
        card["runs"] += 1
        card["ok_runs" if ok else "bad_runs"] += 1
        card["consecutive_bad"] = 0 if ok else card["consecutive_bad"] + 1
        card["score"] = round(100 * (0.7 * card["score"] / 100 + 0.3 * RUN_SCORE[sev]))
        card["recent"] = (card["recent"] + [{"date": date, "run": run_id, "ok": ok, "sev": sev, "codes": codes, "stages": sorted(_stages)}])[-policy["history_keep"]:]
        if ok and card["status"] == "probation":
            card["status"] = "active"
            events.append({"type": "cleared", "agent": aid, "title": card["title"], "reason": "back on track"})
    if not enabled or os.environ.get("AGENCY_HR", "on") == "off":
        _save(perf_path, perf)
        return events
    hires = 0
    for aid in sorted(log.touched):
        card, a = perf["agents"][aid], by_id.get(aid)
        if not a or card["status"] == "fired":
            continue
        verdict = decide(card, a["level"], policy)
        if verdict == "probation" and card["status"] != "probation":
            card["status"] = "probation"
            events.append({"type": "probation", "agent": aid, "title": a["title"], "reason": "%d bad runs in a row" % card["consecutive_bad"], "codes": card["recent"][-1]["codes"]})
        elif verdict == "human":
            card["status"] = "probation"
            events.append({"type": "needs-human", "agent": aid, "title": a["title"], "reason": "executive role; automatic firing is disabled, a human must decide", "codes": card["recent"][-1]["codes"]})
        elif verdict == "fire":
            if hires >= policy["max_hires_per_run"]:
                card["status"] = "probation"
                events.append({"type": "deferred", "agent": aid, "title": a["title"], "reason": "hire limit reached this run; will be replaced next run"})
                continue
            events += _fire_and_hire(perf, ov, a, card, policy, home, date, run_id)
            hires += 1
    if any(e["type"] in ("fired", "hired") for e in events):
        _save(home / "agency" / "hr_overrides.json", ov)
        if regenerate:
            generate.generate(home, ov)
    for e in events:
        if e["type"] in ("fired", "hired", "probation", "needs-human", "cleared", "deferred"):
            perf["history"].append(dict(e, date=date, run=run_id))
    perf["history"] = perf["history"][-200:]
    _save(perf_path, perf)
    return events


def _fire_and_hire(perf, ov, a, card, policy, home, date, run_id):
    old = a["id"]
    codes_recent = card["recent"][-10:]
    reason_codes = sorted({c for r in codes_recent[-3:] for c in r["codes"]})
    base = re.sub(r"-g\d+$", "", old)
    gen = int(a.get("gen", 1)) + 1
    new_id = "%s-g%d" % (base, gen)
    model = a.get("model") or ("opus" if a["level"] <= 1 else "haiku" if (a["kind"] == "ops" and a["level"] == 4) else "sonnet")
    if gen >= policy["upgrade_model_from_generation"] and model in TIERS and TIERS.index(model) < len(TIERS) - 1:
        model = TIERS[TIERS.index(model) + 1]
    title = re.sub(r"\s*\(Gen \d+\)$", "", a["title"]) + " (Gen %d)" % gen
    ov["retired"][old] = {"date": date, "run": run_id, "reason": ", ".join(reason_codes) or "repeated mistakes", "replaced_by": new_id}
    ov["hires"].append({"id": new_id, "replaces": old, "title": title, "division": a["division"], "team": a["team"], "level": a["level"], "reports_to": a["reports_to"],
                        "kind": a["kind"], "focus": a["focus"], "gen": gen, "model": model, "date": date, "lessons": lessons_for(codes_recent)})
    # archive the fired agent's definition (kept in git history too)
    src = next((p for p in (home / ".claude" / "agents" / (old + ".md"), ROOT / ".claude" / "agents" / (old + ".md")) if p.exists()), None)
    if src:
        dst = home / "agency" / "retired" / (old + ".md")
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
    card["status"] = "fired"
    card["fired_on"] = date
    card["replaced_by"] = new_id
    perf["agents"][new_id] = {"runs": 0, "ok_runs": 0, "bad_runs": 0, "consecutive_bad": 0, "score": 100, "status": "active", "gen": gen, "recent": [], "title": title, "hired_on": date, "replaces": old}
    return [{"type": "fired", "agent": old, "title": a["title"], "reason": ", ".join(reason_codes) or "repeated mistakes", "replacement": new_id},
            {"type": "hired", "agent": new_id, "title": title, "replaces": old, "reason": "same role, with lessons from %s" % old, "lessons": len(ov["hires"][-1]["lessons"])}]


def resolve(agent_id, home=None):
    """The agent who currently holds this role (follows fired -> hired chains)."""
    from agency import generate
    return generate.resolve_alias(agent_id, generate.load_overrides(Path(home or home_dir())))


def fire_manual(agent_id, reason="manual decision", home=None):
    """A human (or script) fires an agent now; the same hiring machinery runs, with the same lessons table."""
    from agency import generate
    home = Path(home or home_dir())
    policy = load_policy(home)
    perf_path = home / "data" / "performance.json"
    perf = _load(perf_path, {"agents": {}, "history": []})
    ov = generate.load_overrides(home)
    _, agents = generate.build_org(ov)
    a = next((x for x in agents if x["id"] == agent_id), None)
    if not a:
        raise SystemExit("no active agent with id " + agent_id)
    card = perf["agents"].setdefault(agent_id, {"runs": 0, "ok_runs": 0, "bad_runs": 0, "consecutive_bad": 0, "score": 100, "status": "active", "gen": a.get("gen", 1), "recent": [], "title": a["title"]})
    events = _fire_and_hire(perf, ov, a, card, policy, home, now_date(), "manual")
    events[0]["reason"] = reason
    ov["retired"][agent_id]["reason"] = reason
    _save(home / "agency" / "hr_overrides.json", ov)
    generate.generate(home, ov)
    perf["history"] += [dict(e, date=now_date(), run="manual") for e in events]
    _save(perf_path, perf)
    return events


def cli(argv):
    home = home_dir()
    perf = _load(home / "data" / "performance.json", {"agents": {}, "history": []})
    if argv[:1] == ["scorecard"]:
        rows = sorted(perf["agents"].items(), key=lambda kv: kv[1]["score"])
        print("%-44s %-10s %5s %6s %s" % ("agent", "status", "score", "clean", "streak"))
        for aid, c in rows:
            print("%-44s %-10s %5d %3d/%-3d %s" % (aid[:44], c["status"], c["score"], c["ok_runs"], c["runs"], "bad x%d" % c["consecutive_bad"] if c["consecutive_bad"] else ""))
        return 0
    if argv[:1] == ["fire"] and len(argv) >= 2:
        for e in fire_manual(argv[1], " ".join(argv[2:]) or "manual decision"):
            print("%s: %s -> %s" % (e["type"].upper(), e["agent"], e.get("replacement") or e.get("replaces")))
        return 0
    print("usage: python3 -m orchestrator.hr scorecard | fire <agent-id> [reason]")
    return 2


if __name__ == "__main__":
    import sys
    sys.exit(cli(sys.argv[1:]))
