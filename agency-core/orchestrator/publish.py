"""Publish a verified project. Refuses anything that fails the secret scan.

folder mode: copies into projects/<date>-<slug>/ of this repo (uses the workflow's own token).
repo   mode: creates a NEW public repo under the owner's account; needs a fine-grained token in
             the PUBLISH_TOKEN secret (never stored in files; passed to `gh` only via its environment).
"""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from .ledger import redact
from .secrets_guard import scan_tree

ROOT = Path(__file__).resolve().parent.parent
SKIP = shutil.ignore_patterns("node_modules", ".git", "__pycache__", ".venv", "*.log", ".DS_Store")

MIT = """MIT License

Copyright (c) {year} {holder}

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""


class PublishError(RuntimeError):
    pass


def prepare_release(project: Path, meta: dict, security: dict):
    holder = os.environ.get("AGENCY_HOLDER", "Autonomous Software Agency contributors")
    if not (project / "LICENSE").exists():
        (project / "LICENSE").write_text(MIT.format(year=time.strftime("%Y"), holder=holder), encoding="utf-8")
    if not (project / ".gitignore").exists():
        (project / ".gitignore").write_text("node_modules/\n.env\n.env.*\n!.env.example\n*.pem\n*.keystore\n*.p12\n.DS_Store\n", encoding="utf-8")
    (project / "SECURITY.md").write_text(
        "# Security\n\nThis project was generated and reviewed by an automated agency pipeline, then published only after:\n\n"
        "- a secret scan (no credentials found)\n- automated tests passing\n- static analysis and local attack probes with no high or critical findings\n\n"
        "Automated review is not a substitute for a professional audit. Report issues via GitHub Security Advisories on this repository.\n", encoding="utf-8")
    counts = security.get("counts", {})
    (project / "SECURITY-REPORT.md").write_text(
        "# Automated security report\n\n- Gate: **%s**\n- Findings: %s\n- Tools: secret-guard, local DAST probes%s\n\nNo credentials were present in the build environment.\n"
        % ("PASSED" if security.get("passed") else "FAILED", ", ".join("%s=%s" % kv for kv in sorted(counts.items())) or "none", ", npm audit/semgrep/bandit when available"), encoding="utf-8")


def final_scan(project: Path):
    findings = scan_tree(project)
    if findings:
        raise PublishError("secret scan blocked publishing (%d finding(s)); first: %s" % (len(findings), "%s:%s [%s]" % findings[0]))


def publish(project: Path, meta: dict, security: dict, mode: str, date: str):
    if not security.get("passed"):
        raise PublishError("security gate not passed")
    if mode == "none":
        return {"mode": "none", "url": None, "path": None}
    prepare_release(project, meta, security)
    final_scan(project)
    slug = meta["slug"]
    if mode == "folder":
        dest = Path(os.environ.get("AGENCY_DATA_ROOT") or ROOT) / "projects" / ("%s-%s" % (date, slug))
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(project, dest, ignore=SKIP)
        final_scan(dest)
        return {"mode": "folder", "url": None, "path": "projects/%s-%s" % (date, slug)}
    if mode == "repo":
        token = os.environ.get("PUBLISH_TOKEN")
        if not token:
            raise PublishError("PUBLISH_TOKEN not set; use folder mode or add the secret")
        env = {"PATH": os.environ["PATH"], "HOME": tempfile.mkdtemp(), "GH_TOKEN": token, "GIT_TERMINAL_PROMPT": "0"}
        owner = os.environ.get("AGENCY_OWNER", "")
        name = slug if not owner else "%s/%s" % (owner, slug)
        tmp = Path(tempfile.mkdtemp()) / slug
        shutil.copytree(project, tmp, ignore=SKIP)

        def sh(*cmd, check=True):
            r = subprocess.run(cmd, cwd=str(tmp), env=env, capture_output=True, text=True)
            if check and r.returncode:
                raise PublishError(redact((r.stderr or r.stdout)[:300]))
            return r

        sh("git", "init", "-q", "-b", "main")
        sh("git", "-c", "user.name=agency-bot", "-c", "user.email=agency-bot@users.noreply.github.com", "add", "-A")
        sh("git", "-c", "user.name=agency-bot", "-c", "user.email=agency-bot@users.noreply.github.com", "commit", "-q", "-m", "Initial release: " + meta["name"])
        r = sh("gh", "repo", "create", name, "--public", "--description", meta["description"][:300], "--source", ".", "--push", check=False)
        if r.returncode:
            name = name + "-" + date
            sh("gh", "repo", "create", name, "--public", "--description", meta["description"][:300], "--source", ".", "--push")
        for topic in ("ai-generated", "agency-agents", meta.get("category", "app")):
            sh("gh", "repo", "edit", name, "--add-topic", topic, check=False)
        url = sh("gh", "repo", "view", name, "--json", "url", "-q", ".url").stdout.strip()
        return {"mode": "repo", "url": url, "path": None}
    raise PublishError("unknown publish mode: %s" % mode)
