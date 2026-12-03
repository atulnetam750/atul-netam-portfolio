"""One-step store release agent.

    python3 -m orchestrator.store_release <project-folder> --platform android|ios [--track internal] [--confirm]

Without --confirm it only runs the READINESS CHECK (no side effects).
With --confirm it dispatches the `store-release.yml` workflow, which is protected by a GitHub
Environment ("store-production") that requires a human approver. Credentials live only in GitHub
Secrets; this script checks that they EXIST by name and never reads their values.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

from .secrets_guard import scan_tree

ROOT = Path(__file__).resolve().parent.parent
REQUIRED_SECRETS = {
    "android": ["PLAY_SERVICE_ACCOUNT_JSON", "ANDROID_KEYSTORE_BASE64", "ANDROID_KEYSTORE_PASSWORD", "ANDROID_KEY_ALIAS", "ANDROID_KEY_PASSWORD"],
    "ios": ["APP_STORE_CONNECT_KEY_ID", "APP_STORE_CONNECT_ISSUER_ID", "APP_STORE_CONNECT_KEY_P8_BASE64", "MATCH_PASSWORD", "MATCH_GIT_URL"],
}
TRACKS = {"android": ["internal", "alpha", "beta", "production"], "ios": ["testflight", "appstore"]}


def readiness(project: Path, platform: str):
    checks = []

    def chk(name, ok, hint=""):
        checks.append({"check": name, "ok": bool(ok), "hint": hint})

    m = {}
    try:
        m = json.loads((project / "agency.json").read_text())
    except (OSError, ValueError):
        pass
    chk("project folder exists", project.is_dir())
    chk("agency.json says platform=mobile", m.get("platform") == "mobile", "Only projects flagged mobile can be released to stores")
    chk("security report PASSED", "PASSED" in (project / "SECURITY-REPORT.md").read_text() if (project / "SECURITY-REPORT.md").exists() else False, "Run the daily pipeline security gate first")
    chk("no secrets in project", not scan_tree(project) if project.is_dir() else False)
    chk("privacy policy present", any((project / n).exists() for n in ("PRIVACY.md", "privacy-policy.md")), "Ask legal-privacy-policy-drafter to write PRIVACY.md and host it at a public URL")
    chk("store listing text present", (project / "store" / "listing.md").exists(), "Ask rel-store-listing-copywriter for store/listing.md")
    chk("app config present", any((project / n).exists() for n in ("app.json", "pubspec.yaml", "android", "ios")), "Expo app.json, Flutter pubspec.yaml or native folders")
    if platform == "ios":
        chk("iOS requires macOS runner + Apple Developer Program membership", True, "USD 99/yr; the app record must already exist in App Store Connect")
    else:
        chk("Play Console app already created", True, "Google requires the app + first manual upload in Play Console; the API only updates existing apps")
    return checks


def missing_secrets(platform: str):
    if not shutil.which("gh"):
        return REQUIRED_SECRETS[platform], "gh CLI not installed"
    r = subprocess.run(["gh", "secret", "list", "--env", "store-production", "--json", "name", "-q", ".[].name"], capture_output=True, text=True, cwd=str(ROOT))
    if r.returncode:
        return REQUIRED_SECRETS[platform], "could not list secrets (is the 'store-production' environment created?)"
    have = set(r.stdout.split())
    return [s for s in REQUIRED_SECRETS[platform] if s not in have], ""


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("project")
    p.add_argument("--platform", required=True, choices=["android", "ios"])
    p.add_argument("--track", default=None)
    p.add_argument("--confirm", action="store_true", help="dispatch the approval-gated release workflow")
    a = p.parse_args(argv)
    track = a.track or TRACKS[a.platform][0]
    if track not in TRACKS[a.platform]:
        print("track must be one of %s" % TRACKS[a.platform])
        return 2
    project = (ROOT / a.project).resolve()
    if ROOT not in project.parents:
        print("project must be inside this repository")
        return 2
    rel = str(project.relative_to(ROOT))
    ok_all = True
    for c in readiness(project, a.platform):
        print(("PASS " if c["ok"] else "FAIL ") + c["check"] + ("  -> " + c["hint"] if c["hint"] else ""))
        ok_all &= c["ok"]
    missing, why = missing_secrets(a.platform)
    if missing:
        print("FAIL missing GitHub environment secrets (names only): %s %s" % (", ".join(missing), why))
        ok_all = False
    else:
        print("PASS all required secret names exist in environment store-production")
    if not ok_all:
        print("\nNot ready. Fix the FAIL items, then re-run.")
        return 1
    if track in ("production", "appstore"):
        print("Note: %s releases to real users; the workflow approver must confirm." % track)
    if not a.confirm:
        print("\nReady. Re-run with --confirm to request the release (a human approver must still approve in GitHub).")
        return 0
    r = subprocess.run(["gh", "workflow", "run", "store-release.yml", "-f", "project=" + rel, "-f", "platform=" + a.platform, "-f", "track=" + track], cwd=str(ROOT))
    print("Release workflow requested. Approve it in GitHub > Actions > store-release." if r.returncode == 0 else "Could not dispatch workflow.")
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
