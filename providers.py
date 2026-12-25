"""Free-model selection and job-scoped provider routing."""
import asyncio
import math
import re
import time
from dataclasses import dataclass, field
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit

import httpx

FREE_ROUTER = "openrouter/free"
MODELS = {
    "openrouter": [FREE_ROUTER],
    "ollama": ["llama3"],
    "groq": ["openai/gpt-oss-20b", "openai/gpt-oss-120b", "qwen/qwen3.8-27b"],
    "gemini": ["gemini-3.1-flash-lite", "gemini-2.5-flash-lite", "gemini-2.5-flash"],
}
CHAT_URL = {
    "openrouter": "https://openrouter.ai/api/v1/chat/completions",
    "groq": "https://api.groq.com/openai/v1/chat/completions",
}
OPENROUTER_INTERVAL = 3.1  # 20 requests/minute, shared across keys
MAX_WAIT = 90
MAX_FAILURES = 3


def local_url(url):
    try:
        parts = urlsplit(url)
        return (parts.scheme in ("http", "https") and parts.hostname in
                {"localhost", "127.0.0.1", "::1", "ollama", "host.docker.internal"}
                and parts.username is None and parts.password is None and parts.port != 0
                and parts.path in ("", "/") and not parts.query and not parts.fragment)
    except ValueError:
        return False


def allowed_model(provider, model):
    if provider == "openrouter":
        return model == FREE_ROUTER or bool(re.fullmatch(r"[\w.-]+/[\w.-]+:free", model, re.ASCII))
    if provider == "ollama":
        return bool(re.fullmatch(r"[\w./-]+(:[\w.-]+)?", model)) and not model.endswith((":cloud", "-cloud"))
    return model in MODELS[provider]


def free_text_models(catalog):
    ids = {FREE_ROUTER}
    for item in catalog.get("data", []):
        name = item.get("id", "")
        arch = item.get("architecture") or {}
        if (allowed_model("openrouter", name) and "text" in arch.get("input_modalities", ["text"])
                and "text" in arch.get("output_modalities", ["text"])):
            ids.add(name)
    return [FREE_ROUTER, *sorted(ids - {FREE_ROUTER})]


@dataclass
class Entry:
    provider: str
    index: int
    key: str
    model: str
    priority: int
    used: int = 0
    failures: int = 0
    busy: bool = False
    stopped: bool = False
    retry_at: float = 0
    reason: str = ""
    rejected: set = field(default_factory=set)

    @property
    def label(self):
        display = {"openrouter": "OpenRouter", "groq": "Groq", "gemini": "Gemini"}
        return "Ollama" if self.provider == "ollama" else f"{display[self.provider]} key #{self.index + 1}"


def build_pool(req):
    order = dict.fromkeys([*req.providerOrder, req.provider, *MODELS])
    paused = set(req.disabledKeys)
    pool = []
    for rank, provider in enumerate(order):
        if provider not in MODELS:
            continue
        model = getattr(req, provider + "Model").strip()
        if provider == "ollama":
            if not req.ollamaUrl:
                continue
            if not local_url(req.ollamaUrl):
                raise ValueError("Use a local Ollama URL such as http://localhost:11434.")
            keys = [req.ollamaUrl.rstrip("/")]
        else:
            keys = getattr(req, provider + "Keys")
        seen = set()
        for i, raw in enumerate(keys):
            key = raw.strip()
            if not key or key in seen or key in paused:
                continue
            if not allowed_model(provider, model):
                raise ValueError(f"Choose a supported free model for {provider}.")
            if not re.fullmatch(r"[!-~]+", key):
                raise ValueError(f"Check {provider} key #{i + 1} for spaces or invalid characters.")
            seen.add(key)
            pool.append(Entry(provider, i, key, model, rank))
    if not pool:
        raise ValueError("Add an enabled API key or select a local Ollama model.")
    return pool


class ProviderError(Exception):
    def __init__(self, message, code=0, delay=None):
        super().__init__(message)
        self.code = code
        self.delay = delay


def retry_delay(value):
    if not value:
        return None
    try:
        seconds = float(value)
        return max(0, seconds) if math.isfinite(seconds) else None
    except ValueError:
        try:
            return max(0, parsedate_to_datetime(value).timestamp() - time.time())
        except (ValueError, TypeError, OverflowError):
            return None


def parse_response(response, provider):
    try:
        data = response.json()
    except ValueError:
        data = {}
    if not isinstance(data, dict):
        data = {}
    if not response.is_success or data.get("error"):
        error = data.get("error")
        code = response.status_code
        if response.is_success and isinstance(error, dict):
            raw = str(error.get("code", ""))
            code = int(raw) if re.fullmatch(r"\d{3}", raw) else 502
        reasons = {
            400: "request rejected. Check the model, key and project length",
            401: "The provider rejected this key. Replace it in AI providers or enable a different provider.",
            402: "Account limit reached. Check the remaining free allowance.",
            403: "Access denied. Check model permissions and data settings.",
            404: "model unavailable. Choose another model" if provider != "ollama" else "model missing. Pull it in Ollama first",
            413: "request too large. Shorten the project details",
            429: "Usage limit reached. Wait for the quota to reset or choose another provider.",
        }
        # Never forward provider bodies, headers, client exceptions or credentials to the UI.
        message = reasons.get(code, "Provider unavailable. Retry later or select another provider.")
        raise ProviderError(f"HTTP {code} — {message}", code, retry_delay(response.headers.get("retry-after")))

    try:
        if provider == "gemini":
            candidate = data["candidates"][0]
            finish = candidate.get("finishReason")
            content = "\n".join(p["text"] for p in candidate["content"]["parts"] if not p.get("thought"))
        elif provider == "ollama":
            finish = data.get("done_reason")
            content = data["message"]["content"]
        else:
            choice = data["choices"][0]
            finish = choice.get("finish_reason")
            content = choice["message"]["content"]
    except (IndexError, KeyError, TypeError, AttributeError):
        raise ProviderError("no usable text returned. Try another model") from None
    if finish in ("length", "MAX_TOKENS"):
        raise ProviderError("output truncated. Try concise mode or another model")
    if finish not in ("stop", "STOP", None):
        raise ProviderError("generation interrupted or filtered. Check the prompt")
    if isinstance(content, str):
        content = re.sub(r"<think>.*?(?:</think>|$)", "", content, flags=re.S)
        content = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]", "", content).strip()
        if re.search(r"\w", content):
            return content
    raise ProviderError("model returned empty text")


async def request_text(client, entry, prompt, system, temp):
    provider, key, model = entry.provider, entry.key, entry.model
    messages = [{"role": "system", "content": system}, {"role": "user", "content": prompt}]
    if provider == "gemini":
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        headers = {"x-goog-api-key": key}
        body = {"contents": [{"parts": [{"text": f"{system}\n\n{prompt}"}]}],
                "generationConfig": {"temperature": temp}}
    elif provider == "ollama":
        url, headers = f"{key}/api/chat", {}
        body = {"model": model, "messages": messages, "stream": False, "options": {"temperature": temp}}
    else:
        url, headers = CHAT_URL[provider], {"Authorization": f"Bearer {key}"}
        body = {"model": model, "messages": messages, "temperature": temp}
        if provider == "openrouter":
            body["provider"] = {"max_price": {"prompt": 0, "completion": 0}}
    response = await client.post(url, headers=headers, json=body)
    return parse_response(response, provider)


class RoutingError(Exception):
    """Safe to display to the user."""


class Router:
    def __init__(self, pool, job, client):
        self.pool = pool
        self.job = job
        self.client = client
        self.changed = asyncio.Event()
        self.next_openrouter = 0

    def status(self, entry, state):
        self.job["keyStatus"][f"{entry.provider}#{entry.index}"] = {
            "state": state, "used": entry.used, "reason": entry.reason,
            "retryAt": time.time() + max(0, entry.retry_at - time.monotonic()),
        }

    async def reserve(self):
        # No await between checking availability and claiming a key.
        while True:
            now = time.monotonic()
            ready, waits = [], []
            for entry in self.pool:
                if entry.stopped or entry.busy:
                    continue
                deadline = entry.retry_at
                if entry.provider == "openrouter":
                    deadline = max(deadline, self.next_openrouter)
                if deadline <= now:
                    ready.append(entry)
                else:
                    waits.append(deadline - now)
            if ready:
                entry = min(ready, key=lambda e: (e.priority, e.used))
                entry.busy = True
                if entry.provider == "openrouter":
                    self.next_openrouter = now + OPENROUTER_INTERVAL
                self.status(entry, "working")
                return entry
            if not waits and not any(e.busy for e in self.pool):
                raise self.exhausted()
            self.changed.clear()
            try:
                await asyncio.wait_for(self.changed.wait(), min(waits, default=None))
            except asyncio.TimeoutError:
                pass

    def exhausted(self):
        reasons = [f"{e.label} — {e.reason}" for e in self.pool if e.reason]
        return RoutingError(" | ".join(reasons[:4]) or "No provider available. Retry later.")

    def failure(self, entry, error):
        entry.reason = str(error)
        entry.failures += 1
        # A missing model says nothing about key validity.
        if error.code in (400, 404) and entry.provider != "ollama":
            entry.rejected.add(entry.model)
            for model in MODELS[entry.provider]:
                if model not in entry.rejected:
                    entry.model = model
                    self.status(entry, "fallback")
                    return
        delay = error.delay
        if delay is None:
            delay = 30 if error.code == 429 else 2 ** entry.failures
        permanent = 400 <= error.code < 500 and error.code not in (408, 429)
        if permanent or entry.failures >= MAX_FAILURES or delay > MAX_WAIT:
            entry.stopped = True
            if delay > MAX_WAIT:
                entry.reason += f" Retry in {math.ceil(delay / 60)} min"
            self.status(entry, "unavailable")
        else:
            entry.retry_at = time.monotonic() + delay
            self.status(entry, "cooldown")
        self.job["progressMessage"] = f"{entry.label} — {entry.reason}"

    async def generate(self, prompt, system, temp=0.7):
        for _ in range(max(4, len(self.pool) + 2)):
            entry = await self.reserve()
            try:
                timeout = 300 if entry.provider == "ollama" else 120
                text = await asyncio.wait_for(
                    request_text(self.client, entry, prompt, system, temp), timeout)
                entry.used += 1
                entry.failures = 0
                entry.reason = ""
                self.status(entry, "active")
                return text, entry.provider
            except ProviderError as error:
                self.failure(entry, error)
            except (asyncio.TimeoutError, httpx.TimeoutException):
                self.failure(entry, ProviderError("request timed out"))
            except httpx.HTTPError:
                reason = ("Cannot reach Ollama. Start Ollama and check its local URL." if entry.provider == "ollama"
                          else "Connection failed. Check internet access and retry.")
                self.failure(entry, ProviderError(reason))
            finally:
                entry.busy = False
                self.changed.set()
        raise self.exhausted()
