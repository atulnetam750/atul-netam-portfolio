"""Generator skills: .gitignore, licences, CI, Dockerfiles, Dependabot and repository files."""
import time

from .core import T, skill

TC = "templates"
COMMON_IGNORE = ".DS_Store\nThumbs.db\n.env\n.env.*\n!.env.example\n*.pem\n*.p12\n*.keystore\n"


def G(id, patterns, key):
    skill("gitignore-" + id, TC, ".gitignore for " + id, "Ready-to-use .gitignore for %s projects (secrets excluded)." % id,
          (lambda t, a, p=patterns: "# %s\n%s\n# secrets and OS files\n%s" % (id, p.strip(), COMMON_IGNORE)), [T("", key, mode="contains"), T("", ".env", mode="contains")], ["gitignore", id], inputs="none")


for sid, pats, key in [
    ("node", "node_modules/\nnpm-debug.log*\ndist/\ncoverage/\n.npmrc", "node_modules/"), ("python", "__pycache__/\n*.pyc\n.venv/\nvenv/\n*.egg-info/\n.pytest_cache/\ndist/\nbuild/", "__pycache__/"),
    ("java", "*.class\n*.jar\ntarget/\n.gradle/\nbuild/\nout/", "*.class"), ("go", "*.exe\n*.test\n*.out\nvendor/\nbin/", "vendor/"),
    ("rust", "target/\n**/*.rs.bk\nCargo.lock", "target/"), ("ruby", "*.gem\n.bundle/\nvendor/bundle/\nlog/\ntmp/", ".bundle/"),
    ("php", "vendor/\ncomposer.phar\n*.log\ncache/", "vendor/"), ("swift", ".build/\n*.xcodeproj/xcuserdata/\nDerivedData/\nPods/", "DerivedData/"),
    ("android", "*.apk\n*.aab\n.gradle/\nlocal.properties\nbuild/\n.idea/\ncaptures/", "local.properties"), ("kotlin", "*.class\n.gradle/\nbuild/\nout/", ".gradle/"),
    ("csharp", "bin/\nobj/\n*.user\n.vs/\npackages/", "obj/"), ("cpp", "*.o\n*.obj\n*.so\n*.dylib\n*.a\nbuild/\nCMakeCache.txt\nCMakeFiles/", "CMakeCache.txt"),
    ("c", "*.o\n*.a\n*.out\nbuild/", "*.o"), ("unity", "[Ll]ibrary/\n[Tt]emp/\n[Oo]bj/\n[Bb]uild/\n[Ll]ogs/\n*.csproj\n*.sln", "[Ll]ibrary/"),
    ("unreal", "Binaries/\nIntermediate/\nSaved/\nDerivedDataCache/\n.vs/", "Intermediate/"), ("godot", ".godot/\n.import/\n*.translation\nexport_presets.cfg", ".godot/"),
    ("flutter", ".dart_tool/\n.flutter-plugins\n.packages\nbuild/\n.pub-cache/", ".dart_tool/"), ("dart", ".dart_tool/\n.packages\nbuild/\npubspec.lock", ".dart_tool/"),
    ("elixir", "_build/\ndeps/\n*.ez\n.fetch\nerl_crash.dump", "_build/"), ("haskell", "dist/\ndist-newstyle/\n.stack-work/\n*.hi\n*.o", ".stack-work/"),
    ("scala", "target/\nproject/target/\n.bsp/\n.metals/\n*.class", ".bsp/"), ("r", ".Rhistory\n.RData\n.Rproj.user/\n*.Rcheck/", ".Rproj.user/"),
    ("julia", "*.jl.cov\n*.jl.mem\nManifest.toml\n/docs/build/", "Manifest.toml"), ("lua", "luac.out\n*.rock\n*.o", "luac.out"),
    ("perl", "blib/\n_build/\nMakefile\npm_to_blib\n*.bak", "blib/"), ("terraform", ".terraform/\n*.tfstate\n*.tfstate.*\ncrash.log\n*.tfvars", "*.tfstate"),
    ("jupyter", ".ipynb_checkpoints/\n*.ipynb_checkpoints\n__pycache__/", ".ipynb_checkpoints/"), ("django", "*.pyc\n__pycache__/\ndb.sqlite3\nmedia/\nstaticfiles/\nlocal_settings.py", "db.sqlite3"),
    ("rails", "/log/*\n/tmp/*\n/storage/*\n/public/assets\n.bundle/\nconfig/master.key", "config/master.key"), ("laravel", "/vendor/\n/node_modules/\n/storage/*.key\n.phpunit.result.cache\nHomestead.yaml", "/vendor/"),
    ("wordpress", "wp-config.php\nwp-content/uploads/\nwp-content/cache/\n*.log\n.htaccess", "wp-config.php"), ("vscode", ".vscode/*\n!.vscode/extensions.json\n!.vscode/settings.json\n*.code-workspace", ".vscode/*"),
    ("jetbrains", ".idea/\n*.iml\n*.iws\nout/", ".idea/"), ("macos", ".AppleDouble\n.LSOverride\n._*\n.Spotlight-V100", ".LSOverride"),
    ("windows", "Thumbs.db\nehthumbs.db\nDesktop.ini\n$RECYCLE.BIN/", "Desktop.ini"), ("xcode", "build/\n*.pbxuser\n*.xcuserstate\nxcuserdata/\nDerivedData/", "xcuserdata/"),
    ("desktop-app", "node_modules/\ndist/\nout/\nrelease/\n*.log", "release/"), ("expo", "node_modules/\n.expo/\ndist/\nweb-build/\n*.jks\n*.p8\n*.p12\n*.key\n*.mobileprovision", ".expo/"),
]:
    G(sid, pats, key)

YEAR = lambda a: a.get("year", time.strftime("%Y"))
HOLDER = lambda a: a.get("holder", "Your Name")
MIT_BODY = ("Permission is hereby granted, free of charge, to any person obtaining a copy\nof this software and associated documentation files (the \"Software\"), to deal\nin the Software without restriction, including without limitation the rights\nto use, copy, modify, merge, publish, distribute, sublicense, and/or sell\ncopies of the Software, and to permit persons to whom the Software is\nfurnished to do so, subject to the following conditions:\n\nThe above copyright notice and this permission notice shall be included in all\ncopies or substantial portions of the Software.\n\nTHE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR\nIMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,\nFITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE\nAUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER\nLIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,\nOUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE\nSOFTWARE.")
BSD_DISC = ("THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS \"AS IS\"\nAND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE\nIMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE\nDISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE\nFOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL\nDAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR\nSERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER\nCAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,\nOR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE\nOF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.")
LIC = {
    "mit": ("MIT License", lambda a: "MIT License\n\nCopyright (c) %s %s\n\n%s\n" % (YEAR(a), HOLDER(a), MIT_BODY), "Permission is hereby granted"),
    "isc": ("ISC License", lambda a: "ISC License\n\nCopyright (c) %s %s\n\nPermission to use, copy, modify, and/or distribute this software for any\npurpose with or without fee is hereby granted, provided that the above\ncopyright notice and this permission notice appear in all copies.\n\nTHE SOFTWARE IS PROVIDED \"AS IS\" AND THE AUTHOR DISCLAIMS ALL WARRANTIES\nWITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF\nMERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR\nANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES\nWHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN\nACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF\nOR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.\n" % (YEAR(a), HOLDER(a)), "Permission to use, copy, modify"),
    "bsd-2-clause": ("BSD 2-Clause License", lambda a: "BSD 2-Clause License\n\nCopyright (c) %s, %s\n\nRedistribution and use in source and binary forms, with or without\nmodification, are permitted provided that the following conditions are met:\n\n1. Redistributions of source code must retain the above copyright notice, this\n   list of conditions and the following disclaimer.\n\n2. Redistributions in binary form must reproduce the above copyright notice,\n   this list of conditions and the following disclaimer in the documentation\n   and/or other materials provided with the distribution.\n\n%s\n" % (YEAR(a), HOLDER(a), BSD_DISC), "Redistribution and use"),
    "bsd-3-clause": ("BSD 3-Clause License", lambda a: "BSD 3-Clause License\n\nCopyright (c) %s, %s\n\nRedistribution and use in source and binary forms, with or without\nmodification, are permitted provided that the following conditions are met:\n\n1. Redistributions of source code must retain the above copyright notice, this\n   list of conditions and the following disclaimer.\n\n2. Redistributions in binary form must reproduce the above copyright notice,\n   this list of conditions and the following disclaimer in the documentation\n   and/or other materials provided with the distribution.\n\n3. Neither the name of the copyright holder nor the names of its\n   contributors may be used to endorse or promote products derived from\n   this software without specific prior written permission.\n\n%s\n" % (YEAR(a), HOLDER(a), BSD_DISC), "Neither the name"),
    "unlicense": ("The Unlicense", lambda a: "This is free and unencumbered software released into the public domain.\n\nAnyone is free to copy, modify, publish, use, compile, sell, or\ndistribute this software, either in source code form or as a compiled\nbinary, for any purpose, commercial or non-commercial, and by any means.\n\nFor more information, please refer to <https://unlicense.org>\n", "public domain"),
}
for sid, (name, fn, key) in LIC.items():
    skill("license-" + sid, TC, name + " text", "Licence file (args: holder, year). Not legal advice.", (lambda t, a, fn=fn: fn(a)), [T("", key, mode="contains"), T("", "Acme Inc", mode="contains", holder="Acme Inc") if sid != "unlicense" else T("", "unencumbered", mode="contains")], ["license", sid], inputs="none")

CI = {  # id: (setup steps, commands)
    "node": ("      - uses: actions/setup-node@v4\n        with: { node-version: \"20\", cache: npm }", "npm ci\n          npm test --if-present\n          npm run build --if-present"),
    "python": ("      - uses: actions/setup-python@v5\n        with: { python-version: \"3.12\", cache: pip }", "pip install -r requirements.txt\n          python -m pytest -q"),
    "go": ("      - uses: actions/setup-go@v5\n        with: { go-version: stable }", "go vet ./...\n          go test ./..."),
    "rust": ("      - uses: dtolnay/rust-toolchain@stable", "cargo fmt --check\n          cargo clippy -- -D warnings\n          cargo test"),
    "java-maven": ("      - uses: actions/setup-java@v4\n        with: { distribution: temurin, java-version: \"21\", cache: maven }", "mvn -B verify"),
    "java-gradle": ("      - uses: actions/setup-java@v4\n        with: { distribution: temurin, java-version: \"21\", cache: gradle }", "./gradlew build"),
    "dotnet": ("      - uses: actions/setup-dotnet@v4\n        with: { dotnet-version: \"8.0.x\" }", "dotnet restore\n          dotnet build --no-restore\n          dotnet test --no-build"),
    "ruby": ("      - uses: ruby/setup-ruby@v1\n        with: { ruby-version: \"3.3\", bundler-cache: true }", "bundle exec rake"),
    "php": ("      - uses: shivammathur/setup-php@v2\n        with: { php-version: \"8.3\" }", "composer install --no-progress\n          vendor/bin/phpunit"),
    "swift": ("      - uses: maxim-lobanov/setup-xcode@v1\n        with: { xcode-version: latest-stable }", "swift build\n          swift test"),
    "flutter": ("      - uses: subosito/flutter-action@v2\n        with: { channel: stable }", "flutter pub get\n          flutter analyze\n          flutter test"),
    "deno": ("      - uses: denoland/setup-deno@v2\n        with: { deno-version: v2.x }", "deno lint\n          deno test"),
    "bun": ("      - uses: oven-sh/setup-bun@v2", "bun install --frozen-lockfile\n          bun test"),
    "elixir": ("      - uses: erlef/setup-beam@v1\n        with: { elixir-version: \"1.16\", otp-version: \"26\" }", "mix deps.get\n          mix test"),
    "cmake": ("      - run: sudo apt-get update && sudo apt-get install -y --no-install-recommends cmake build-essential", "cmake -B build\n          cmake --build build\n          ctest --test-dir build"),
    "expo": ("      - uses: actions/setup-node@v4\n        with: { node-version: \"20\", cache: npm }", "npm ci\n          npx expo-doctor\n          npm test --if-present"),
}
for sid, (setup, cmds) in CI.items():
    skill("ci-github-" + sid, TC, "GitHub Actions CI for " + sid, "Least-privilege CI workflow (read-only token, pinned major versions).",
          (lambda t, a, setup=setup, cmds=cmds: "name: CI\non:\n  push:\n    branches: [main]\n  pull_request:\npermissions:\n  contents: read\njobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v4\n        with: { persist-credentials: false }\n%s\n      - run: |\n          %s\n" % (setup, cmds)),
          [T("", "permissions:\n  contents: read", mode="contains"), T("", "actions/checkout@v4", mode="contains")], ["ci", "github-actions", sid], inputs="none")

DOCKER = {
    "node": "FROM node:20-alpine\nWORKDIR /app\nCOPY package*.json ./\nRUN npm ci --omit=dev\nCOPY . .\nUSER node\nEXPOSE 3000\nCMD [\"node\", \"index.js\"]",
    "python": "FROM python:3.12-slim\nWORKDIR /app\nCOPY requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt\nCOPY . .\nRUN useradd -m app\nUSER app\nEXPOSE 8000\nCMD [\"python\", \"main.py\"]",
    "fastapi": "FROM python:3.12-slim\nWORKDIR /app\nCOPY requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt\nCOPY . .\nRUN useradd -m app\nUSER app\nEXPOSE 8000\nCMD [\"uvicorn\", \"main:app\", \"--host\", \"0.0.0.0\", \"--port\", \"8000\"]",
    "go": "FROM golang:1.22-alpine AS build\nWORKDIR /src\nCOPY . .\nRUN CGO_ENABLED=0 go build -o /out/app .\n\nFROM gcr.io/distroless/static-debian12\nCOPY --from=build /out/app /app\nUSER nonroot\nEXPOSE 8080\nENTRYPOINT [\"/app\"]",
    "rust": "FROM rust:1.77 AS build\nWORKDIR /src\nCOPY . .\nRUN cargo build --release\n\nFROM gcr.io/distroless/cc-debian12\nCOPY --from=build /src/target/release/app /app\nUSER nonroot\nENTRYPOINT [\"/app\"]",
    "java": "FROM eclipse-temurin:21-jre-alpine\nWORKDIR /app\nCOPY target/app.jar app.jar\nRUN adduser -D app\nUSER app\nEXPOSE 8080\nENTRYPOINT [\"java\", \"-jar\", \"app.jar\"]",
    "dotnet": "FROM mcr.microsoft.com/dotnet/sdk:8.0 AS build\nWORKDIR /src\nCOPY . .\nRUN dotnet publish -c Release -o /out\n\nFROM mcr.microsoft.com/dotnet/aspnet:8.0\nWORKDIR /app\nCOPY --from=build /out .\nUSER app\nEXPOSE 8080\nENTRYPOINT [\"dotnet\", \"App.dll\"]",
    "ruby": "FROM ruby:3.3-slim\nWORKDIR /app\nCOPY Gemfile* ./\nRUN bundle install\nCOPY . .\nRUN useradd -m app\nUSER app\nEXPOSE 3000\nCMD [\"bundle\", \"exec\", \"rackup\", \"-o\", \"0.0.0.0\"]",
    "php": "FROM php:8.3-apache\nCOPY . /var/www/html/\nUSER www-data\nEXPOSE 80",
    "nginx-static": "FROM nginx:1.27-alpine\nCOPY . /usr/share/nginx/html\nEXPOSE 80",
    "deno": "FROM denoland/deno:2.0.0\nWORKDIR /app\nCOPY . .\nRUN deno cache main.ts\nUSER deno\nEXPOSE 8000\nCMD [\"run\", \"--allow-net\", \"main.ts\"]",
    "bun": "FROM oven/bun:1\nWORKDIR /app\nCOPY . .\nRUN bun install --frozen-lockfile\nUSER bun\nEXPOSE 3000\nCMD [\"bun\", \"run\", \"index.ts\"]",
}
for sid, body in DOCKER.items():
    skill("dockerfile-" + sid, TC, "Dockerfile for " + sid, "Pinned base image, non-root user.", (lambda t, a, body=body: body + "\n"), [T("", "FROM ", mode="contains"), T("", "latest", mode="check", check=lambda o: ":latest" not in o)], ["docker", sid], inputs="none")

DEPENDABOT = {"npm": "npm", "pip": "pip", "gomod": "gomod", "cargo": "cargo", "maven": "maven", "gradle": "gradle", "bundler": "bundler", "composer": "composer", "github-actions": "github-actions", "docker": "docker", "nuget": "nuget", "swift": "swift", "pub": "pub", "terraform": "terraform"}
for sid, eco in DEPENDABOT.items():
    skill("dependabot-" + sid, TC, "Dependabot config for " + sid, "Weekly updates, grouped.", (lambda t, a, eco=eco: "version: 2\nupdates:\n  - package-ecosystem: \"%s\"\n    directory: \"/\"\n    schedule:\n      interval: \"weekly\"\n    open-pull-requests-limit: 5\n" % eco), [T("", 'package-ecosystem: "%s"' % eco, mode="contains")], ["dependabot", sid], inputs="none")

FILES = {
    "issue-template-bug": ("Bug report issue template", "name: Bug report\ndescription: Something is not working\nlabels: [bug]\nbody:\n  - type: textarea\n    attributes: { label: What happened?, description: Steps to reproduce, expected and actual behaviour }\n    validations: { required: true }\n  - type: input\n    attributes: { label: Version }\n", "name: Bug report"),
    "issue-template-feature": ("Feature request issue template", "name: Feature request\ndescription: Suggest an idea\nlabels: [enhancement]\nbody:\n  - type: textarea\n    attributes: { label: What problem does this solve? }\n    validations: { required: true }\n", "name: Feature request"),
    "pull-request-template": ("Pull request template", "## What changed\n\n## Why\n\n## How to test\n\n- [ ] Tests added or updated\n- [ ] No secrets or credentials included\n- [ ] Docs updated\n", "No secrets"),
    "codeowners": ("CODEOWNERS", "# Replace with real handles\n*       @your-username\n/.github/  @your-username\n", "@your-username"),
    "security-policy": ("SECURITY.md", "# Security Policy\n\n## Reporting a vulnerability\n\nPlease use GitHub's private vulnerability reporting (Security tab > Report a vulnerability). Do not open a public issue.\n\nWe aim to acknowledge reports within 3 business days.\n\n## Supported versions\n\nThe latest release receives security fixes.\n", "private vulnerability reporting"),
    "contributing": ("CONTRIBUTING.md", "# Contributing\n\n1. Fork and create a branch.\n2. Make focused changes with tests.\n3. Run the test suite and linters.\n4. Open a pull request describing what and why.\n\nBy contributing you agree your work is licensed under the project's licence.\n", "Open a pull request"),
    "code-of-conduct": ("Code of Conduct (short)", "# Code of Conduct\n\nBe respectful. No harassment, discrimination or personal attacks. Assume good intent, give constructive feedback, and welcome newcomers. Maintainers may remove content and ban repeat offenders.\n", "Be respectful"),
    "editorconfig": (".editorconfig", "root = true\n\n[*]\ncharset = utf-8\nend_of_line = lf\ninsert_final_newline = true\ntrim_trailing_whitespace = true\nindent_style = space\nindent_size = 2\n\n[*.py]\nindent_size = 4\n\n[Makefile]\nindent_style = tab\n", "root = true"),
    "prettierrc": (".prettierrc", "{\n  \"singleQuote\": true,\n  \"semi\": true,\n  \"printWidth\": 100,\n  \"trailingComma\": \"all\"\n}\n", "printWidth"),
    "pre-commit-config": (".pre-commit-config.yaml", "repos:\n  - repo: https://github.com/pre-commit/pre-commit-hooks\n    rev: v4.6.0\n    hooks:\n      - id: check-merge-conflict\n      - id: end-of-file-fixer\n      - id: trailing-whitespace\n      - id: detect-private-key\n", "detect-private-key"),
    "makefile-basic": ("Makefile (test/lint/run)", ".PHONY: test lint run\ntest:\n\t@echo \"add test command\"\nlint:\n\t@echo \"add lint command\"\nrun:\n\t@echo \"add run command\"\n", ".PHONY"),
    "readme-skeleton": ("README skeleton", "# Project name\n\nOne-sentence description.\n\n## Features\n\n## Quick start\n\n```bash\n# install and run\n```\n\n## Tests\n\n## Security\n\nReport vulnerabilities privately; see SECURITY.md.\n\n## Licence\n", "## Quick start"),
    "changelog-keepachangelog": ("CHANGELOG (Keep a Changelog)", "# Changelog\n\nAll notable changes are documented here. Format: Keep a Changelog; versioning: SemVer.\n\n## [Unreleased]\n\n### Added\n### Changed\n### Fixed\n", "## [Unreleased]"),
    "funding-yml": ("FUNDING.yml", "# github: [your-username]\n# ko_fi: your-username\n", "github:"),
    "gitattributes": (".gitattributes", "* text=auto eol=lf\n*.png binary\n*.jpg binary\n*.pdf binary\n", "text=auto"),
    "release-drafter": ("Release notes config", "changelog:\n  categories:\n    - title: Features\n      labels: [enhancement]\n    - title: Fixes\n      labels: [bug]\n    - title: Other\n      labels: ['*']\n", "changelog:"),
    "privacy-policy-short": ("Privacy policy starter (not legal advice)", "# Privacy Policy\n\nThis app collects no personal data and sends nothing to servers. Data you enter stays on your device.\n\nIf this changes, this page will be updated and the app will say so.\n\nContact: add an email or issue tracker link.\n\n_This is a starter, not legal advice. Review it for your situation._\n", "collects no personal data"),
    "robots-txt": ("robots.txt (allow all)", "User-agent: *\nAllow: /\n", "User-agent"),
    "security-txt": ("security.txt", "Contact: mailto:security@example.com\nExpires: 2030-01-01T00:00:00Z\nPreferred-Languages: en\n", "Contact:"),
    "csp-strict": ("Strict Content-Security-Policy header", "Content-Security-Policy: default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'\n", "object-src 'none'"),
    "security-headers-nginx": ("nginx security headers", "add_header X-Content-Type-Options nosniff always;\nadd_header X-Frame-Options DENY always;\nadd_header Referrer-Policy no-referrer always;\nadd_header Permissions-Policy \"geolocation=(), camera=(), microphone=()\" always;\nadd_header Strict-Transport-Security \"max-age=63072000; includeSubDomains\" always;\n", "Strict-Transport-Security"),
    "env-example": (".env.example", "# Copy to .env (git-ignored). Never commit real values.\nAPI_KEY=your_key_here\nDATABASE_URL=postgres://user:pass@localhost:5432/db\n", "your_key_here"),
}
for sid, (title, body, key) in FILES.items():
    skill("file-" + sid, TC, title, "Generate " + title + ".", (lambda t, a, body=body: body), [T("", key, mode="contains")], ["template", sid], inputs="none")
