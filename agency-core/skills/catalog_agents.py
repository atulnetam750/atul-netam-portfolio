"""One LLM-backed skill per agent: run that role on a task through the provider router.

Usage: python3 -m skills run as-sec-web-pentester "review ./app for XSS"   (needs a connected AI provider)
"""
import json
import os
import tempfile
from pathlib import Path

from .core import T, skill

ROOT = Path(__file__).resolve().parent.parent
ORG = json.loads((ROOT / "data" / "org.json").read_text(encoding="utf-8"))


def _make(a):
    tools = [t.strip() for t in a["tools"].split(",")]

    def fn(text, args):
        from orchestrator import llm
        backend = args.get("_backend") or os.environ.get("LLM_BACKEND", "auto")
        cwd = Path(args.get("workdir") or tempfile.mkdtemp(prefix="skill-"))
        task = "Task (from the user):\n" + text + "\n\nAnswer as your role. Be concrete and brief. Never include secrets."
        out, _ = llm.run_agent(a["id"], "skill", task, tools=tools, cwd=cwd, max_turns=int(args.get("turns", 6)), backend=backend)
        return out

    return fn


for a in ORG["agents"]:
    skill("as-" + a["id"], "agent-" + a["division"], "Act as: " + a["title"], "Run the %s (%s) on your task: %s." % (a["title"], a["team"], a["focus"]), _make(a),
          [T("check structure", "[mock]", mode="contains", _backend="mock")], ["agent", a["division"], a["team"]], inputs="task description", kind="agent")
