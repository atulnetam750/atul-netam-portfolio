"""Deterministic offline responses so the whole pipeline can be tested for free."""
from __future__ import annotations

import json
import os
from pathlib import Path

IDEAS = [
    {"name": "Focus Garden", "slug": "focus-garden", "pitch": "A calm focus timer that grows a tiny garden as you finish sessions.", "category": "productivity", "platform": "web", "audience": "students and remote workers", "evidence": ["demo"], "scores": {"impact": 8, "feasibility": 9, "novelty": 6, "distribution": 7}},
    {"name": "Regex Dojo", "slug": "regex-dojo", "pitch": "Bite-size regex puzzles with instant feedback, fully offline.", "category": "developer-tools", "platform": "web", "audience": "developers", "evidence": ["demo"], "scores": {"impact": 7, "feasibility": 9, "novelty": 7, "distribution": 8}},
    {"name": "Unit Pal", "slug": "unit-pal", "pitch": "A fast offline unit and recipe converter that lives in your browser.", "category": "utilities", "platform": "web", "audience": "home cooks", "evidence": ["demo"], "scores": {"impact": 6, "feasibility": 10, "novelty": 4, "distribution": 6}},
]


def _idea(ctx):
    return ctx.get("idea") or IDEAS[0]


SERVER_XSS = """import http.server, os, urllib.parse


class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).get("q", [""])[0]
        body = ("<html><body><h1>Search</h1>" + q + "</body></html>").encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


http.server.HTTPServer((os.environ.get("HOST", "127.0.0.1"), int(os.environ["PORT"])), H).serve_forever()
"""


def respond(stage, prompt, cwd: Path, ctx):
    scenario = os.environ.get("MOCK_SCENARIO", "good")
    if stage == "scout":
        return "```json\n%s\n```" % json.dumps({"ideas": IDEAS})
    if stage == "rank":
        return "```json\n%s\n```" % json.dumps({"scores": [{"slug": i["slug"], **i["scores"]} for i in ctx.get("ideas", IDEAS)]})
    if stage == "decide":
        return "GO. Chosen for the highest combined score and clear one-day scope."
    if stage == "plan":
        tasks = [
            {"title": "Define MVP scope and acceptance criteria", "division": "prd", "assignee": "prd-mvp-definer", "subtasks": ["List must-have features", "Write acceptance criteria"]},
            {"title": "Design the interface", "division": "des", "assignee": "des-ui-designer", "subtasks": ["Layout and states", "Accessibility pass"]},
            {"title": "Build the app", "division": "fe", "assignee": "fe-vanilla-js-engineer", "subtasks": ["Implement UI", "Persist data locally"]},
            {"title": "Write and run tests", "division": "qa", "assignee": "qa-unit-test-engineer", "subtasks": ["Unit tests", "Edge cases"]},
            {"title": "Security review and local pen-test", "division": "sec", "assignee": "sec-web-pentester", "subtasks": ["SAST and secrets", "Local DAST probes"]},
            {"title": "Write README and launch drafts", "division": "mkt", "assignee": "mkt-readme-copywriter", "subtasks": ["README", "Social drafts"]},
        ]
        return "```json\n%s\n```" % json.dumps({"tasks": tasks})
    if stage == "design":
        i = _idea(ctx)
        (cwd / "DESIGN.md").write_text("# %s design\n\n## Screens\n- Home: title, short pitch, primary action\n\n## States\nEmpty, loading, error, success all covered.\n\n## Accessibility\nKeyboard, 44px targets, AA contrast, reduced motion.\n" % i["name"], encoding="utf-8")
        return "Wrote DESIGN.md."
    if stage == "build":
        i = _idea(ctx)
        (cwd / "index.html").write_text(
            "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            "<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'self'\">"
            "<title>%s</title><link rel=\"stylesheet\" href=\"design/tokens.css\"><link rel=\"stylesheet\" href=\"design/base.css\"><link rel=\"stylesheet\" href=\"style.css\"></head>"
            "<body><main class=\"wrap\"><h1>%s</h1><p class=\"muted\">%s</p><button type=\"button\">Get started</button></main></body></html>\n" % (i["name"], i["name"], i["pitch"]), encoding="utf-8")
        (cwd / "style.css").write_text(".wrap { max-width: 40rem; margin: 0 auto; padding: var(--space-8) var(--space-4); }\nh1 { font-size: var(--text-2xl); line-height: 1.15; }\n", encoding="utf-8")
        (cwd / "package.json").write_text(json.dumps({"name": i["slug"], "version": "0.1.0", "private": True, "scripts": {"test": "node --test"}}, indent=2) + "\n")
        (cwd / "agency.json").write_text(json.dumps({"name": i["name"], "slug": i["slug"], "description": i["pitch"], "type": "static", "platform": i["platform"], "category": i["category"], "apis": []}, indent=2) + "\n")
        meta = json.loads((cwd / "agency.json").read_text())
        if scenario == "xss":
            (cwd / "server.py").write_text(SERVER_XSS)
            meta.update(type="python", start="python3 server.py")
        elif scenario == "secret":
            (cwd / "config.js").write_text("module.exports = { key: '" + "sk-" + "ant-" + "Zq8Lm2Vx9TnR4bYc7WdH3sKp" + "' };\n")
        elif scenario == "keyed-api":
            from . import apis
            keyed = next((a["name"] for a in apis.load() if a["auth"] == "apiKey" and a["https"]), "")
            meta["apis"] = [keyed]
        (cwd / "agency.json").write_text(json.dumps(meta, indent=2) + "\n")
        return "Built static app (demo)."
    if stage == "tests" and scenario == "failing-tests":
        (cwd / "app.test.js").write_text("const test = require('node:test');\nconst assert = require('node:assert');\ntest('this must fail', () => { assert.strictEqual(1 + 1, 3); });\n")
        return "Wrote tests."
    if stage == "tests":
        (cwd / "app.test.js").write_text(
            "const test = require('node:test');\nconst assert = require('node:assert');\nconst fs = require('fs');\n"
            "test('index has a title and heading', () => {\n  const h = fs.readFileSync(__dirname + '/index.html', 'utf8');\n"
            "  assert.match(h, /<title>.+<\\/title>/);\n  assert.match(h, /<h1>.+<\\/h1>/);\n});\n", encoding="utf-8")
        return "Wrote tests."
    if stage == "review":
        return "```json\n%s\n```" % json.dumps({"findings": [{"severity": "info", "title": "Static page, no user input handled", "fix": "none needed"}]})
    if stage == "fix":
        return "No changes needed (demo)."
    if stage == "marketing":
        i = _idea(ctx)
        (cwd / "README.md").write_text("# %s\n\n%s\n\n## Run\n\nOpen `index.html` in a browser.\n\n## Test\n\n`npm test`\n" % (i["name"], i["pitch"]), encoding="utf-8")
        (cwd / "marketing").mkdir(exist_ok=True)
        (cwd / "marketing" / "launch-drafts.md").write_text("# Launch drafts (human review required)\n\n- X: Built %s today. %s\n" % (i["name"], i["pitch"]), encoding="utf-8")
        return "Wrote README and drafts."
    if stage == "skill":
        return "[mock] " + prompt[:200]
    return ""
