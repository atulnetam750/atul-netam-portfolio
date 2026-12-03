"""Public activity ledger. Every string is redacted before it touches disk."""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

from .secrets_guard import redact

MAX_EVENTS = 1500


def now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _clean(o):
    if isinstance(o, str):
        return redact(o)
    if isinstance(o, list):
        return [_clean(x) for x in o]
    if isinstance(o, dict):
        return {k: _clean(v) for k, v in o.items()}
    return o


def write_json(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(_clean(obj), indent=1) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def read_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


class Ledger:
    def __init__(self, data_dir: Path, run_id: str, on_change=None):
        self.dir = Path(data_dir)
        self.run_id = run_id
        self.on_change = on_change
        self.tasks = []
        self.stages = []
        self.state = {"run_id": run_id, "status": "starting", "started": now(), "updated": now(), "stage": None,
                      "stages": self.stages, "active_agents": [], "cost_usd": 0.0, "demo": False}

    def event(self, agent, stage, message, level="info"):
        line = json.dumps(_clean({"t": now(), "run": self.run_id, "agent": agent, "stage": stage, "level": level, "msg": message[:500]}))
        p = self.dir / "events.jsonl"
        p.parent.mkdir(parents=True, exist_ok=True)
        lines = p.read_text(encoding="utf-8").splitlines() if p.exists() else []
        lines.append(line)
        p.write_text("\n".join(lines[-MAX_EVENTS:]) + "\n", encoding="utf-8")

    def task(self, tid, title, division, assignee, status="todo", parent=None, stage=None):
        t = {"id": tid, "title": title, "division": division, "assignee": assignee, "status": status,
             "parent": parent, "stage": stage, "run": self.run_id, "updated": now()}
        for i, x in enumerate(self.tasks):
            if x["id"] == tid:
                self.tasks[i] = t
                break
        else:
            self.tasks.append(t)
        self.flush()
        return t

    def set_task(self, tid, status):
        for t in self.tasks:
            if t["id"] == tid:
                t["status"], t["updated"] = status, now()
        self.flush()

    def stage_start(self, name, owner):
        self.state["stage"] = name
        self.state["active_agents"] = [owner]
        self.stages.append({"name": name, "owner": owner, "status": "running", "started": now()})
        self.event(owner, name, "stage started")
        self.flush()

    def stage_end(self, name, status="done", note=""):
        for s in self.stages:
            if s["name"] == name:
                s.update(status=status, ended=now(), note=note[:300])
        self.state["active_agents"] = []
        self.event("orchestrator", name, "stage %s %s" % (name, status), "info" if status == "done" else "warn")
        self.flush()

    def add_cost(self, usd):
        self.state["cost_usd"] = round(self.state["cost_usd"] + (usd or 0.0), 4)

    def finish(self, status):
        self.state.update(status=status, stage=None, active_agents=[], ended=now())
        self.flush()

    def flush(self):
        self.state["updated"] = now()
        write_json(self.dir / "state.json", self.state)
        write_json(self.dir / "tasks.json", {"run": self.run_id, "tasks": self.tasks})
        if self.on_change:
            self.on_change()
