"""Secret detection and redaction. Everything public passes through here.

CLI:  python3 -m orchestrator.secrets_guard scan <path> [--staged]
Exit 1 if anything key-shaped is found. Matched values are NEVER printed.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

PATTERNS = [
    ("anthropic-key", re.compile(r"sk-ant-[A-Za-z0-9_\-]{20,}")),
    ("openai-key", re.compile(r"sk-(?:proj-)?[A-Za-z0-9_\-]{32,}")),
    ("github-token", re.compile(r"gh[pousr]_[A-Za-z0-9]{36,}")),
    ("github-pat", re.compile(r"github_pat_[A-Za-z0-9_]{50,}")),
    ("aws-access-key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("google-api-key", re.compile(r"AIza[0-9A-Za-z_\-]{35}")),
    ("slack-token", re.compile(r"xox[baprs]-[A-Za-z0-9\-]{10,}")),
    ("stripe-live-key", re.compile(r"\b[sr]k_live_[0-9a-zA-Z]{20,}")),
    ("private-key-block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP |ENCRYPTED )?PRIVATE KEY-----")),
    ("service-account-json", re.compile(r'"type"\s*:\s*"service_account"')),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}")),
    ("generic-assignment", re.compile(r"""(?i)\b(?:api[_-]?key|secret|token|passwd|password)\b\s*[:=]\s*['"][A-Za-z0-9_\-/+=]{24,}['"]""")),
]
PLACEHOLDER = re.compile(r"(?i)(example|placeholder|your[_-]|replace|changeme|xxxx|dummy|fake|test[_-]?key|<.*>|\$\{)")
BAD_NAMES = re.compile(r"(?i)(^\.env(\..+)?$|\.pem$|\.p12$|\.pfx$|\.jks$|\.keystore$|\.mobileprovision$|^id_(rsa|ed25519|ecdsa)$|^AuthKey_.*\.p8$|service[-_]account.*\.json$|\.npmrc$)")
ALLOWED_NAMES = {".env.example", ".env.sample", ".env.template"}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build", ".next", "workspace"}
SECRET_ENV_NAME = re.compile(r"(?i)(key|token|secret|password|passwd|credential)")
MAX_BYTES = 2_000_000


def known_env_secrets() -> list[str]:
    vals = []
    for k, v in os.environ.items():
        if SECRET_ENV_NAME.search(k) and len(v) >= 8 and not v.isdigit():
            vals.append(v)
    return sorted(set(vals), key=len, reverse=True)


def redact(text: str) -> str:
    """Remove anything secret-shaped, and any live environment secret value, from text."""
    if not text:
        return text
    for v in known_env_secrets():
        text = text.replace(v, "[REDACTED]")
    for name, rx in PATTERNS:
        text = rx.sub("[REDACTED:%s]" % name, text)
    return text


def scan_text(text: str):
    """Yield (line_no, rule) for each finding. Never yields the matched value."""
    for i, line in enumerate(text.splitlines(), 1):
        for name, rx in PATTERNS:
            m = rx.search(line)
            if m and not PLACEHOLDER.search(m.group(0)) and not (name == "generic-assignment" and PLACEHOLDER.search(line)):
                yield i, name


def scan_file(path: Path):
    findings = []
    if BAD_NAMES.search(path.name) and path.name not in ALLOWED_NAMES:
        findings.append((str(path), 0, "sensitive-filename"))
        return findings
    try:
        if path.stat().st_size > MAX_BYTES:
            return findings
        data = path.read_bytes()
    except OSError:
        return findings
    if b"\0" in data[:4096]:
        return findings
    text = data.decode("utf-8", errors="ignore")
    for ln, rule in scan_text(text):
        findings.append((str(path), ln, rule))
    for v in known_env_secrets():
        if v in text:
            findings.append((str(path), 0, "live-env-secret-value"))
            break
    return findings


def scan_tree(root: Path):
    findings = []
    root = Path(root)
    files = [root] if root.is_file() else (p for p in root.rglob("*") if p.is_file())
    for p in files:
        if any(part in SKIP_DIRS for part in p.relative_to(root.parent if root.is_file() else root).parts):
            continue
        findings.extend(scan_file(p))
    return findings


def staged_files():
    out = subprocess.run(["git", "diff", "--cached", "--name-only", "--diff-filter=ACM"], capture_output=True, text=True)
    return [Path(x) for x in out.stdout.splitlines() if x]


def main(argv):
    if len(argv) < 2 or argv[0] != "scan":
        print(__doc__)
        return 2
    if "--staged" in argv:
        findings = [f for p in staged_files() for f in scan_file(p)]
    else:
        findings = scan_tree(Path(argv[1]))
    for path, ln, rule in findings:
        print("SECRET-GUARD: %s:%s [%s]" % (path, ln or "-", rule))
    if findings:
        print("Blocked: %d potential secret(s). Values are not shown." % len(findings))
        return 1
    print("secret-guard: clean")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
