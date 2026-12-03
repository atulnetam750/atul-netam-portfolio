"""Test + security verification of a generated project.

Everything that executes generated code runs with a SCRUBBED environment (no keys, no tokens)
and probes target 127.0.0.1 only.
"""
from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

from .secrets_guard import scan_tree

SEV_ORDER = {"info": 0, "low": 1, "medium": 2, "high": 3, "critical": 4}
BLOCKING = {"high", "critical"}


def scrubbed_env(extra=None):
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": tempfile.mkdtemp(prefix="agency-home-"),
           "LANG": "C.UTF-8", "CI": "1", "NODE_ENV": "test", "npm_config_update_notifier": "false"}
    env.update(extra or {})
    return env


def run(cmd, cwd, timeout=300, env=None):
    try:
        r = subprocess.run(cmd, cwd=str(cwd), env=env or scrubbed_env(), capture_output=True, text=True, timeout=timeout)
        return r.returncode, (r.stdout + r.stderr)[-4000:]
    except subprocess.TimeoutExpired:
        return 124, "timeout after %ss" % timeout
    except FileNotFoundError as e:
        return 127, str(e)


def manifest(project: Path):
    try:
        return json.loads((project / "agency.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def run_tests(project: Path):
    """Return {"passed": bool, "ran": str, "output": str}."""
    if (project / "package.json").exists():
        pkg = json.loads((project / "package.json").read_text(encoding="utf-8"))
        if pkg.get("dependencies") or pkg.get("devDependencies"):
            rc, out = run(["npm", "install", "--ignore-scripts", "--no-audit", "--no-fund"], project, 300)
            if rc != 0:
                return {"passed": False, "ran": "npm install", "output": out}
        rc, out = run(["npm", "test", "--silent"], project, 300)
        return {"passed": rc == 0, "ran": "npm test", "output": out}
    if any(project.rglob("test_*.py")) or any(project.rglob("*_test.py")):
        rc, out = run([sys.executable, "-m", "pytest", "-q"], project, 300)
        return {"passed": rc == 0, "ran": "pytest", "output": out}
    return {"passed": False, "ran": "none", "output": "No tests found. The QA gate requires tests."}


def static_audit(project: Path):
    findings = []
    for path, ln, rule in scan_tree(project):
        findings.append({"tool": "secret-guard", "severity": "critical", "title": "Possible secret (%s)" % rule, "where": "%s:%s" % (Path(path).relative_to(project) if str(path).startswith(str(project)) else path, ln)})
    if (project / "package-lock.json").exists() and shutil.which("npm"):
        rc, out = run(["npm", "audit", "--omit=dev", "--json"], project, 120)
        try:
            vul = json.loads(out[out.find("{"):]).get("metadata", {}).get("vulnerabilities", {})
            for sev in ("critical", "high"):
                if vul.get(sev):
                    findings.append({"tool": "npm-audit", "severity": sev, "title": "%d %s dependency vulnerabilities" % (vul[sev], sev), "where": "package-lock.json"})
        except ValueError:
            pass
    for tool, cmd in (("bandit", ["bandit", "-r", ".", "-q", "-f", "json", "-ll"]),):
        if shutil.which(cmd[0]) and any(project.rglob("*.py")):
            rc, out = run(cmd, project, 120)
            try:
                for r in json.loads(out[out.find("{"):]).get("results", []):
                    findings.append({"tool": tool, "severity": r["issue_severity"].lower(), "title": r["issue_text"], "where": "%s:%s" % (r["filename"], r["line_number"])})
            except ValueError:
                pass
    if shutil.which("semgrep"):
        rc, out = run(["semgrep", "--config", "p/security-audit", "--json", "--quiet", "."], project, 240)
        try:
            for r in json.loads(out[out.find("{"):]).get("results", []):
                sev = {"ERROR": "high", "WARNING": "medium", "INFO": "low"}.get(r["extra"].get("severity"), "low")
                findings.append({"tool": "semgrep", "severity": sev, "title": r["extra"].get("message", r["check_id"])[:200], "where": "%s:%s" % (r["path"], r["start"]["line"])})
        except (ValueError, KeyError):
            pass
    return findings


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class LocalServer:
    def __init__(self, project: Path):
        self.project, self.port, self.proc = project, free_port(), None

    def __enter__(self):
        m = manifest(self.project)
        env = scrubbed_env({"PORT": str(self.port), "HOST": "127.0.0.1", "NODE_ENV": "production"})
        if m.get("type", "static") == "static":
            cmd = [sys.executable, "-m", "http.server", str(self.port), "--bind", "127.0.0.1"]
        else:
            cmd = m.get("start", "npm start").split()
        self.proc = subprocess.Popen(cmd, cwd=str(self.project), env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(60):
            try:
                socket.create_connection(("127.0.0.1", self.port), 0.5).close()
                return self
            except OSError:
                time.sleep(0.5)
        raise RuntimeError("app did not start on 127.0.0.1:%d" % self.port)

    def __exit__(self, *a):
        if self.proc:
            self.proc.terminate()
            try:
                self.proc.wait(5)
            except subprocess.TimeoutExpired:
                self.proc.kill()


def _get(port, path, headers=None, method="GET"):
    req = urllib.request.Request("http://127.0.0.1:%d%s" % (port, path), headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=8) as r:
            return r.status, dict(r.headers), r.read(200_000).decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read(50_000).decode("utf-8", "ignore")
    except Exception:
        return 0, {}, ""


def dast_local(project: Path):
    """Attack probes against the app on localhost only. Returns findings."""
    f = []
    try:
        srv = LocalServer(project).__enter__()
    except RuntimeError as e:
        return [{"tool": "dast", "severity": "medium", "title": str(e), "where": "startup"}]
    try:
        port = srv.port
        st, h, body = _get(port, "/")
        hl = {k.lower(): v for k, v in h.items()}
        if st != 200:
            f.append({"tool": "dast", "severity": "medium", "title": "Root returned HTTP %s" % st, "where": "/"})
        if "content-security-policy" not in hl and "content-security-policy" not in body.lower():
            f.append({"tool": "dast", "severity": "low", "title": "No Content-Security-Policy", "where": "/"})
        if "x-content-type-options" not in hl:
            f.append({"tool": "dast", "severity": "low", "title": "Missing X-Content-Type-Options", "where": "/"})
        payload = "<script>alert(1337)</script>"
        for p in ("/?q=", "/?search=", "/?name=", "/?id="):
            _, _, b = _get(port, p + urllib.request.quote(payload))
            if payload in b:
                f.append({"tool": "dast", "severity": "high", "title": "Reflected XSS via query parameter", "where": p})
        for p in ("/..%2f..%2f..%2f..%2fetc/passwd", "/%2e%2e/%2e%2e/%2e%2e/etc/passwd", "/../../../../etc/passwd"):
            _, _, b = _get(port, p)
            if "root:" in b and "/bin/" in b:
                f.append({"tool": "dast", "severity": "critical", "title": "Path traversal exposes system files", "where": p})
        for p, sig in (("/.env", "="), ("/.git/config", "[core]"), ("/.git/HEAD", "ref:")):
            s, _, b = _get(port, p)
            if s == 200 and sig in b:
                f.append({"tool": "dast", "severity": "high", "title": "Sensitive file exposed", "where": p})
        for p in ("/?id=1%27", "/?q=%27%20OR%201%3D1--"):
            _, _, b = _get(port, p)
            if any(sig in b for sig in ("SQL syntax", "SQLSTATE", "sqlite3.OperationalError", "unterminated quoted string")):
                f.append({"tool": "dast", "severity": "high", "title": "SQL error disclosure (possible injection)", "where": p})
        _, _, b = _get(port, "/%00")
        if any(sig in b for sig in ("Traceback (most recent", "node_modules/", "at Object.<anonymous>")):
            f.append({"tool": "dast", "severity": "medium", "title": "Stack trace disclosure", "where": "/%00"})
        s, h, _ = _get(port, "/", headers={"Origin": "https://evil.example"})
        hl = {k.lower(): v for k, v in h.items()}
        if hl.get("access-control-allow-origin") in ("*", "https://evil.example") and hl.get("access-control-allow-credentials") == "true":
            f.append({"tool": "dast", "severity": "high", "title": "CORS reflects arbitrary origin with credentials", "where": "/"})
    finally:
        srv.__exit__()
    return f


def gate(findings):
    """Return (passed, blocking_findings)."""
    block = [x for x in findings if x["severity"] in BLOCKING]
    return (not block), block
