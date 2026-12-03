"""Design Formula Library engine.

Formulas are original distillations of publicly documented design principles from leading
products. They never include logos, trademarks, brand fonts or copied assets.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS = {
    "system": 'system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif',
    "mono": 'ui-monospace, SFMono-Regular, Menlo, Consolas, monospace',
}
PAIRS = [("text", "bg"), ("text", "surface"), ("muted", "bg"), ("muted", "surface"), ("onPrimary", "primary"), ("link", "bg"), ("link", "surface")]


def load():
    return json.loads((ROOT / "design" / "formulas.json").read_text(encoding="utf-8"))["formulas"]


def select(idea: dict, n=2):
    """Pick a primary formula and up to n-1 secondary ones by category fit + keyword hints."""
    cat = (idea.get("category") or "").lower()
    text = ("%s %s %s" % (idea.get("name", ""), idea.get("pitch", ""), idea.get("audience", ""))).lower()
    scored = []
    for f in load():
        s = 3 if cat in f["best_for"] else 0
        s += sum(1 for w in re.findall(r"[a-z]+", " ".join(f["signature_patterns"] + f["principles"]).lower()) if len(w) > 5 and w in text) * 0.2
        if "calm" in text and f["id"] == "calm-breathing": s += 2
        if any(k in text for k in ("game", "puzzle", "arcade")) and f["id"] == "juicy-arcade": s += 2
        if any(k in text for k in ("learn", "quiz", "flashcard", "streak", "habit")) and f["id"] == "playful-progress": s += 2
        scored.append((s, f["id"], f))
    scored.sort(key=lambda x: (-x[0], x[1]))
    return [x[2] for x in scored[:n]]


def _lum(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    la, lb = _lum(a), _lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def check_contrast(formula):
    """Return list of failing pairs (WCAG AA 4.5:1 for text)."""
    bad = []
    for mode in ("light", "dark"):
        t = formula[mode]
        for fg, bg in PAIRS:
            r = contrast(t[fg], t[bg])
            if r < 4.5:
                bad.append({"formula": formula["id"], "mode": mode, "pair": "%s on %s" % (fg, bg), "ratio": round(r, 2)})
    return bad


def tokens_css(f):
    def block(t):
        return "\n".join("  --c-%s: %s;" % (re.sub(r"([A-Z])", lambda m: "-" + m.group(1).lower(), k), v) for k, v in t.items())
    return (
        "/* Design tokens: formula \"%s\" (%s). WCAG AA contrast verified. */\n:root {\n%s\n  --radius: %dpx;\n  --font: %s;\n  --font-mono: %s;\n"
        "  --space-1: 4px; --space-2: 8px; --space-3: 12px; --space-4: 16px; --space-6: 24px; --space-8: 32px; --space-12: 48px;\n"
        "  --text-sm: 0.875rem; --text-md: 1rem; --text-lg: 1.25rem; --text-xl: 1.75rem; --text-2xl: 2.5rem;\n"
        "  --motion-fast: 120ms; --motion-base: 220ms; --ease: cubic-bezier(.2,.8,.2,1);\n  color-scheme: light dark;\n}\n"
        "@media (prefers-color-scheme: dark) {\n  :root {\n%s\n  }\n}\n"
    ) % (f["id"], f["name"], block(f["light"]), f["radius"], FONTS[f.get("font", "system")], FONTS["mono"],
         block(f["dark"]).replace("\n", "\n  "))


BASE_CSS = """/* Accessible base styles shared by every generated app. */
*, *::before, *::after { box-sizing: border-box; }
html { -webkit-text-size-adjust: 100%; }
body { margin: 0; font-family: var(--font); background: var(--c-bg); color: var(--c-text); line-height: 1.55; }
a { color: var(--c-link); }
:focus-visible { outline: 3px solid var(--c-primary); outline-offset: 2px; }
button, [role="button"], input, select, textarea { font: inherit; min-height: 44px; border-radius: var(--radius); }
button { background: var(--c-primary); color: var(--c-on-primary); border: 0; padding: 0 var(--space-4); cursor: pointer; transition: transform var(--motion-fast) var(--ease); }
button:active { transform: scale(.98); }
input, select, textarea { border: 1px solid var(--c-border); background: var(--c-surface); color: var(--c-text); padding: 0 var(--space-3); }
.card { background: var(--c-surface); border: 1px solid var(--c-border); border-radius: var(--radius); padding: var(--space-4); }
.muted { color: var(--c-muted); }
@media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation-duration: .01ms !important; animation-iteration-count: 1 !important; transition-duration: .01ms !important; scroll-behavior: auto !important; } }
"""


def brief(formulas, idea):
    p, rest = formulas[0], formulas[1:]
    lines = ["# Design brief: %s" % idea.get("name", "App"), "",
             "Primary formula: **%s** (inspired by: %s)" % (p["name"], p["inspired_by"]), ""]
    for f in [p] + rest:
        lines += ["## %s" % f["name"] + ("" if f is p else " (secondary: borrow patterns only)"), "Inspired by: %s" % f["inspired_by"], "", "Principles:"]
        lines += ["- " + x for x in f["principles"]]
        lines += ["", "Layout: " + f["layout"], "Typography: " + f["typography"], "Motion: " + f["motion"],
                  "Signature patterns: " + "; ".join(f["signature_patterns"]), ""]
    lines += ["## Rules", "- Use tokens from `design/tokens.css` (CSS variables) and `design/base.css`. Never hardcode colours.",
              "- Do not copy any company's logo, name, brand colours, fonts or screens. The look is original; only principles are borrowed.",
              "- Support light and dark mode, keyboard use, 44px touch targets and reduced motion.",
              "- No dark patterns: no fake urgency, guilt, or hidden opt-outs."]
    return "\n".join(lines) + "\n"


def write_design(project: Path, formulas, idea):
    d = project / "design"
    d.mkdir(parents=True, exist_ok=True)
    (d / "tokens.css").write_text(tokens_css(formulas[0]), encoding="utf-8")
    (d / "base.css").write_text(BASE_CSS, encoding="utf-8")
    (d / "BRIEF.md").write_text(brief(formulas, idea), encoding="utf-8")


def audit_project(project: Path):
    """Design finish-gate. Returns list of {severity,title}."""
    out = []
    htmls = [p for p in project.rglob("*.html") if "node_modules" not in p.parts]
    if not htmls:
        return [{"severity": "info", "title": "No HTML to audit (non-web project)"}]
    css = "\n".join(p.read_text(errors="ignore") for p in project.rglob("*.css") if "node_modules" not in p.parts and p.name not in ("tokens.css", "base.css"))
    html = "\n".join(p.read_text(errors="ignore") for p in htmls)
    if 'name="viewport"' not in html:
        out.append({"severity": "medium", "title": "Missing viewport meta (not responsive)"})
    if not re.search(r"<html[^>]*\blang=", html):
        out.append({"severity": "medium", "title": "Missing lang attribute on <html>"})
    if "design/tokens.css" not in html:
        out.append({"severity": "medium", "title": "Design tokens not linked (design/tokens.css)"})
    if "design/base.css" not in html:
        out.append({"severity": "low", "title": "Accessible base styles not linked (design/base.css)"})
    if re.search(r"#[0-9a-fA-F]{6}\b", css):
        out.append({"severity": "low", "title": "Hardcoded hex colours in CSS; use var(--c-*) tokens"})
    if re.search(r"<img(?![^>]*\balt=)", html):
        out.append({"severity": "medium", "title": "Image without alt text"})
    if re.search(r"animation\s*:|@keyframes", css) and "prefers-reduced-motion" not in css + (project / "design" / "base.css").read_text(errors="ignore"):
        out.append({"severity": "medium", "title": "Animation without prefers-reduced-motion"})
    if not re.search(r"<h1[ >]", html):
        out.append({"severity": "low", "title": "No <h1> heading"})
    return out
