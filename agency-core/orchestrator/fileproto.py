"""File protocol for models without tool use (free-tier chat APIs).

The model reads the working directory from the prompt and answers with
    <file path="relative/path.ext"> ...content... </file>
blocks. Writes are confined to the working directory and heavily restricted.
"""
from __future__ import annotations

import re
from pathlib import Path

from .secrets_guard import BAD_NAMES, ALLOWED_NAMES, scan_text

SKIP = {"node_modules", ".git", "__pycache__", ".venv", "dist", "build"}
MAX_FILE = 400_000
MAX_FILES = 80
BLOCK = re.compile(r'<file\s+path="([^"]+)"\s*>\n?(.*?)\n?</file>', re.S)

PROTOCOL = """\
You cannot run tools. To create or replace files, output each file in exactly this form and nothing else is applied:
<file path="relative/path.ext">
FULL FILE CONTENT
</file>
Rules: relative paths only, no '..', no hidden folders (.git, .github), no .env or key files, never include secrets or API keys.
Always output complete files (not diffs). You may add a short plain-text explanation outside the blocks."""


def listing(cwd: Path, budget=24000):
    """Directory listing plus contents of small text files, within a character budget."""
    files = [p for p in sorted(cwd.rglob("*")) if p.is_file() and not any(x in SKIP for x in p.relative_to(cwd).parts)]
    out, used = ["Files in the working directory:"], 0
    for p in files[:200]:
        out.append("- %s (%d bytes)" % (p.relative_to(cwd), p.stat().st_size))
    for p in files:
        if p.stat().st_size > 12000 or used > budget:
            continue
        try:
            t = p.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        used += len(t)
        out.append('\n<existing path="%s">\n%s\n</existing>' % (p.relative_to(cwd), t))
    return "\n".join(out)


def safe_target(cwd: Path, rel: str):
    if not rel or rel.startswith(("/", "\\", "~")) or ".." in Path(rel).parts or "\x00" in rel or re.match(r"^[A-Za-z]:", rel):
        return None
    p = Path(rel)
    if any(part.startswith(".") and part not in (".gitignore",) for part in p.parts):
        return None
    if BAD_NAMES.search(p.name) and p.name not in ALLOWED_NAMES:
        return None
    t = (cwd / p).resolve()
    if cwd.resolve() not in t.parents:
        return None
    return t


def apply(cwd: Path, text: str):
    """Write file blocks found in `text`. Returns (written_paths, rejected)."""
    written, rejected = [], []
    for rel, content in BLOCK.findall(text):
        rel = rel.strip()
        t = safe_target(cwd, rel)
        if t is None or len(content) > MAX_FILE or len(written) >= MAX_FILES or list(scan_text(content)):
            rejected.append(rel)
            continue
        t.parent.mkdir(parents=True, exist_ok=True)
        t.write_text(content if content.endswith("\n") else content + "\n", encoding="utf-8")
        written.append(rel)
    return written, rejected
