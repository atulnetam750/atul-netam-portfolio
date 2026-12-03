"""AI provider registry + failover router.

Works with zero paid subscriptions: free-tier APIs and local Ollama are first-class. When a provider
runs out of quota/tokens mid-task the router marks it exhausted and the SAME call continues on the
next best connected provider. Keys come only from environment variables (the desktop app injects
them from the OS keychain); they are never written to disk, logs or the public data files.
"""
from __future__ import annotations

import json
import os
import re
import socket
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# name: label, env key var, OpenAI-compatible base URL, default model, free?
# Model names change often: override with AGENCY_MODEL_<NAME> (e.g. AGENCY_MODEL_GROQ).
PROVIDERS = {
    "anthropic": dict(label="Claude (Anthropic)", key="ANTHROPIC_API_KEY", base=None, model=None, free=False, quality=100),
    "gemini": dict(label="Google Gemini (free tier)", key="GEMINI_API_KEY", base="https://generativelanguage.googleapis.com/v1beta/openai", model="gemini-2.0-flash", free=True, quality=80),
    "openrouter": dict(label="OpenRouter (free models)", key="OPENROUTER_API_KEY", base="https://openrouter.ai/api/v1", model="meta-llama/llama-3.3-70b-instruct:free", free=True, quality=70),
    "groq": dict(label="Groq (free tier)", key="GROQ_API_KEY", base="https://api.groq.com/openai/v1", model="llama-3.3-70b-versatile", free=True, quality=68),
    "mistral": dict(label="Mistral (free tier)", key="MISTRAL_API_KEY", base="https://api.mistral.ai/v1", model="mistral-small-latest", free=True, quality=62),
    "cerebras": dict(label="Cerebras (free tier)", key="CEREBRAS_API_KEY", base="https://api.cerebras.ai/v1", model="llama-3.3-70b", free=True, quality=60),
    "github": dict(label="GitHub Models (free)", key="GITHUB_MODELS_TOKEN", base="https://models.inference.ai.azure.com", model="gpt-4o-mini", free=True, quality=58),
    "ollama": dict(label="Ollama (local, unlimited)", key=None, base="http://127.0.0.1:11434/v1", model="llama3.1", free=True, quality=40),
}
DEFAULT_ORDER = ["anthropic", "gemini", "openrouter", "groq", "mistral", "cerebras", "github", "ollama"]
HEAVY_STAGES = {"build", "fix", "tests", "review"}


class QuotaError(RuntimeError):
    """Out of quota / tokens / credits / rate-limited for a long time."""
    def __init__(self, msg, cooldown=None):
        super().__init__(msg)
        self.cooldown = cooldown


class TransientError(RuntimeError):
    """Timeouts, 5xx, overloaded, truncated output."""


class AuthError(RuntimeError):
    """Bad or missing key: provider is unusable this run."""


QUOTA_RX = re.compile(r"(?i)(rate.?limit|quota|usage limit|credit balance|insufficient|exceeded|too many requests|resource.?exhausted|billing|out of (tokens|credits)|limit reached|429|402)")
TRANSIENT_RX = re.compile(r"(?i)(overloaded|timeout|timed out|temporar|unavailable|502|503|504|529|connection (reset|refused)|try again)")
AUTH_RX = re.compile(r"(?i)(invalid.{0,12}(api.?key|token)|unauthorized|401|403|permission denied|authentication)")


def classify(text: str, status: int = 0):
    """Return an exception instance describing why a provider call failed."""
    t = "%s %s" % (status, text or "")
    if status in (401, 403) or (AUTH_RX.search(t) and not QUOTA_RX.search(t)):
        return AuthError("auth failed (%s)" % (status or "key"))
    if status in (402, 429) or QUOTA_RX.search(t):
        m = re.search(r"(?i)retry.?after\D{0,5}(\d+)", t)
        daily = re.search(r"(?i)(per day|daily|billing|credit|usage limit|quota)", t) is not None
        return QuotaError("quota/rate limit", cooldown=(int(m.group(1)) if m else None) if not daily else 86400)
    return TransientError((text or "error")[:120])


def env_key(name: str):
    k = PROVIDERS[name]["key"]
    return os.environ.get(k) if k else None


def base_url(name: str) -> str:
    return os.environ.get("AGENCY_BASE_URL_" + name.upper(), PROVIDERS[name]["base"] or "")


def model_for(name: str) -> str:
    return os.environ.get("AGENCY_MODEL_" + name.upper(), PROVIDERS[name]["model"] or "")


def ollama_up() -> bool:
    try:
        host = re.sub(r"^https?://", "", base_url("ollama")).split("/")[0]
        h, _, p = host.partition(":")
        socket.create_connection((h, int(p or 80)), 0.4).close()
        return True
    except (OSError, ValueError):
        return False


def connected(name: str) -> bool:
    if name == "anthropic":
        return bool(os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("CLAUDE_CODE_OAUTH_TOKEN") or os.environ.get("AGENCY_ALLOW_CLAUDE_LOGIN"))
    if name == "ollama":
        return ollama_up()
    return bool(env_key(name))


def chat(name: str, system: str, user: str, *, timeout=240, max_tokens=8000):
    """OpenAI-compatible chat completion. Returns (text, tokens_in, tokens_out)."""
    key = env_key(name)
    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = "Bearer " + key
    if name == "openrouter":
        headers["X-Title"] = "Autonomous Software Agency"
    body = json.dumps({"model": model_for(name), "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
                       "temperature": 0.3, "max_tokens": max_tokens}).encode()
    req = urllib.request.Request(base_url(name).rstrip("/") + "/chat/completions", data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = json.loads(r.read().decode("utf-8", "ignore"))
    except urllib.error.HTTPError as e:
        raw = e.read(4000).decode("utf-8", "ignore")
        ra = e.headers.get("Retry-After")
        err = classify(raw + (" retry-after %s" % ra if ra else ""), e.code)
        raise err
    except (urllib.error.URLError, socket.timeout, TimeoutError, ConnectionError) as e:
        raise TransientError(str(e)[:120])
    except ValueError:
        raise TransientError("bad JSON from provider")
    if "error" in data and not data.get("choices"):
        raise classify(json.dumps(data["error"])[:400], 0)
    ch = (data.get("choices") or [{}])[0]
    text = (ch.get("message") or {}).get("content") or ""
    if ch.get("finish_reason") == "length":
        raise TransientError("output truncated (context or token limit)")
    if not text.strip():
        raise TransientError("empty response")
    u = data.get("usage") or {}
    return text, int(u.get("prompt_tokens") or 0), int(u.get("completion_tokens") or 0)


class Router:
    def __init__(self, order=None, strategy=None, on_event=None, state_file=None):
        env_order = os.environ.get("AGENCY_PROVIDER_ORDER")
        self.order = [x for x in (order or (env_order.split(",") if env_order else DEFAULT_ORDER)) if x in PROVIDERS]
        self.strategy = strategy or os.environ.get("AGENCY_STRATEGY", "best-first")  # best-first | free-first
        self.on_event = on_event
        self.state_file = Path(state_file) if state_file else None
        self.stats = {n: dict(calls=0, ok=0, tokens_in=0, tokens_out=0, status="ready", until=0, last_error="") for n in PROVIDERS}
        self.active = None

    def _say(self, msg):
        if self.on_event:
            self.on_event(msg)

    def usable(self, name):
        s = self.stats[name]
        if s["status"] in ("dead", "exhausted"):
            return False
        if s["status"] == "cooldown" and time.time() < s["until"]:
            return False
        if s["status"] == "cooldown":
            s["status"] = "ready"
        return connected(name)

    def candidates(self, stage):
        order = list(self.order)
        if self.strategy == "free-first" and stage not in HEAVY_STAGES:
            order.sort(key=lambda n: (not PROVIDERS[n]["free"], self.order.index(n)))
        return [n for n in order if self.usable(n)]

    def mark(self, name, err):
        s = self.stats[name]
        s["last_error"] = str(err)[:120]
        if isinstance(err, AuthError):
            s["status"] = "dead"
        elif isinstance(err, QuotaError):
            if err.cooldown and err.cooldown <= 900:
                s["status"], s["until"] = "cooldown", time.time() + err.cooldown
            else:
                s["status"] = "exhausted"
        else:
            s["fails"] = s.get("fails", 0) + 1
            if s["fails"] >= 2:
                s["status"], s["until"], s["fails"] = "cooldown", time.time() + 120, 0
        self.save()

    def record(self, name, tin=0, tout=0):
        s = self.stats[name]
        s["calls"] += 1
        s["ok"] += 1
        s["tokens_in"] += tin
        s["tokens_out"] += tout
        s["fails"] = 0
        if self.active != name:
            self._say("provider switched to %s%s" % (PROVIDERS[name]["label"], "" if self.active is None else " (previous: %s)" % PROVIDERS[self.active]["label"]))
            self.active = name
        self.save()

    def snapshot(self):
        rows = []
        for n in self.order:
            s = self.stats[n]
            conn = connected(n)
            status = "not-connected" if not conn else ("active" if n == self.active and s["status"] == "ready" else s["status"])
            rows.append(dict(name=n, label=PROVIDERS[n]["label"], free=PROVIDERS[n]["free"], connected=conn, status=status,
                             calls=s["calls"], tokens_in=s["tokens_in"], tokens_out=s["tokens_out"], last_error=s["last_error"]))
        return {"strategy": self.strategy, "active": self.active, "providers": rows, "updated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}

    def save(self):
        if self.state_file:
            try:
                self.state_file.parent.mkdir(parents=True, exist_ok=True)
                self.state_file.write_text(json.dumps(self.snapshot(), indent=1) + "\n", encoding="utf-8")
            except OSError:
                pass
