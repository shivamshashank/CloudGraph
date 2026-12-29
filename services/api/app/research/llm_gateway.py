"""One local door to the LLM for an experiment.

The agents, the claim extractor and the single LLM all send their calls here. The
gateway holds the key, adds the settings of the run, writes every call to a file
with its tokens and cost, and refuses a call that could go over the spending cap.
"""

import dataclasses
import hashlib
import json
import lzma
import re
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable

import requests

# (status, body). Raises requests.RequestException if no reply came back.
Reply = tuple[int, dict[str, Any]]
Upstream = Callable[[dict[str, Any]], Reply]

DEEPSEEK_URL = "https://api.deepseek.com/chat/completions"
# Dollars per million tokens, off-peak, from
# https://api-docs.deepseek.com/quick_start/pricing/ on 25 December 2026.
# Peak hours cost twice as much. deepseek-v4-pro was then DeepSeek-V4-Pro-0813.
PRICES = {
    "deepseek-v4-pro": {"cached": 0.022, "input": 0.66, "output": 1.98},
    "deepseek-flash": {"cached": 0.003, "input": 0.15, "output": 0.60},
}
PEAK_HOURS = ((1, 4), (6, 10))  # UTC, Monday to Friday
UPSTREAM_TIMEOUT = 610  # DeepSeek itself gives up after 10 minutes
_TRIES = 3
_BUSY = {429, 500, 502, 503, 504}


@dataclasses.dataclass(frozen=True)
class ModelSettings:
    """What every call of a run has in common."""

    # The model of the study. The other one costs several times more.
    model: str = "deepseek-flash"
    # "off" or an effort. DeepSeek ignores the temperature when thinking is on.
    thinking: str = "off"
    max_tokens: int = 8192

    def apply(self, request: dict[str, Any]) -> dict[str, Any]:
        """The request as it is sent to the provider."""
        sent = {**request, "model": self.model, "max_tokens": self.max_tokens}
        sent.pop("reasoning_effort", None)
        sent["thinking"] = {"type": "disabled"}
        if self.thinking != "off":
            sent["thinking"] = {"type": "enabled"}
            sent["reasoning_effort"] = self.thinking
        return sent


def is_peak(moment: datetime) -> bool:
    """Whether DeepSeek charges double. Chinese holidays are counted as peak."""
    moment = moment.astimezone(timezone.utc)
    return moment.weekday() < 5 and any(a <= moment.hour < b for a, b in PEAK_HOURS)


def cost_of(usage: dict[str, Any], model: str, peak: bool) -> float:
    """Dollars for one reply."""
    price = PRICES[model]
    cached = int(usage.get("prompt_cache_hit_tokens") or 0)
    dollars = (
        cached * price["cached"]
        + (int(usage["prompt_tokens"]) - cached) * price["input"]
        + int(usage["completion_tokens"]) * price["output"]
    ) / 1e6
    return dollars * (2 if peak else 1)


def deepseek(key: str) -> Upstream:
    """The real model."""

    def send(payload: dict[str, Any]) -> Reply:
        reply = requests.post(
            DEEPSEEK_URL,
            headers={"Authorization": f"Bearer {key}"},
            json=payload,
            timeout=UPSTREAM_TIMEOUT,
        )
        try:
            return reply.status_code, reply.json()
        except ValueError:
            return reply.status_code, {"error": reply.text[:500]}

    return send


def stand_in(payload: dict[str, Any]) -> Reply:
    """A free imitation, to test the whole flow. It does not reason at all.

    It answers in the right form and names a service picked by a checksum.
    """
    prompt = payload["messages"][-1]["content"]
    pick = int(hashlib.sha256(prompt.encode()).hexdigest(), 16)
    if "'root_causes'" in prompt:
        listed = re.search(r"Services in the system: (.+)\.", prompt)
        services = listed[1].split(", ") if listed else ["unknown"]
        kinds = re.findall(r"^ {2}- (\w+):", prompt, re.M)
        first, second = (services[(pick >> n) % len(services)] for n in (0, 9))
        answer = {
            "title": f"{first} failed",
            "summary": f"{first} failed and this reached {second}.",
            "cause": f"{first} caused the incident. {first} calls {second}.",
            "root_causes": [{"service": first, "fault_type": kinds[pick % len(kinds)]}],
            "propagation": [{"from": first, "to": second}],
        }
    elif "atomic factual claims" in prompt:
        text = prompt.split("RCA text:\n")[1].split("\n\n")[0]
        answer = {
            "claims": [
                {"claim_id": f"claim-{n}", "text": part, "claim_type": "general"}
                for n, part in enumerate(re.split(r"(?<=\.)\s+", text), start=1)
            ]
        }
    else:
        answer = {"finding": "Nothing was looked at.", "confidence": 0.5}
    content = json.dumps(answer)
    return 200, {
        "model": payload["model"],
        "system_fingerprint": "stand-in",
        "choices": [{"finish_reason": "stop", "message": {"content": content}}],
        "usage": {
            "prompt_tokens": len(json.dumps(payload["messages"])) // 3,
            "completion_tokens": len(content) // 3,
        },
    }


def _packed(path: Path) -> Path:
    return path.with_name(path.name + ".xz")


def pack(path: Path) -> None:
    """Compress a finished .jsonl file. Every prompt repeats, so it shrinks a lot."""
    if not path.exists():
        return
    whole = path.read_bytes()
    part = path.with_name(path.name + ".part")
    part.write_bytes(lzma.compress(whole, preset=9))
    if lzma.decompress(part.read_bytes()) != whole:
        raise OSError(f"{path} could not be compressed")
    part.replace(_packed(path))
    path.unlink()


def _unpack(path: Path) -> None:
    """Undo pack, so that a run can go on. The plain file always counts first."""
    if not path.exists() and _packed(path).exists():
        part = path.with_name(path.name + ".part")
        part.write_bytes(lzma.decompress(_packed(path).read_bytes()))
        part.replace(path)
        _packed(path).unlink()


def read_lines(path: Path) -> list[dict[str, Any]]:
    """The records of a .jsonl file, packed or not.

    A last line cut off by a crash is dropped.
    """
    if not path.exists():
        if not _packed(path).exists():
            return []
        text = lzma.decompress(_packed(path).read_bytes()).decode("utf-8")
        return [json.loads(line) for line in text.split("\n") if line]
    text = path.read_text(encoding="utf-8")
    whole = text[: text.rfind("\n") + 1]
    if whole != text:
        path.write_text(whole, encoding="utf-8")
    return [json.loads(line) for line in whole.split("\n") if line]


def add_line(path: Path, record: dict[str, Any]) -> None:
    """Append one record."""
    _unpack(path)
    with path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record, ensure_ascii=False) + "\n")


class Gateway:  # pylint: disable=too-many-instance-attributes
    """Serves /chat/completions on this machine only."""

    def __init__(
        self, upstream: Upstream, settings: ModelSettings, cap: float, log: Path
    ):
        self.upstream, self.settings, self.cap, self.log = upstream, settings, cap, log
        # What the calls are for. Set by the runner before each run.
        self.label: dict[str, str] = {}
        # Why no more calls are allowed, once that is so.
        self.stopped: str | None = None
        self.retry_wait = 5.0
        self._lock = threading.Lock()
        self._reserved = 0.0
        # Money spent before a restart counts too.
        self.spent = sum(record["cost"] for record in read_lines(log))
        self._server = ThreadingHTTPServer(("127.0.0.1", 0), self._handler())
        self._server.daemon_threads = True
        self.url = f"http://127.0.0.1:{self._server.server_address[1]}"

    def __enter__(self) -> "Gateway":
        threading.Thread(target=self._server.serve_forever, daemon=True).start()
        return self

    def __exit__(self, *_exc: object) -> None:
        self._server.shutdown()
        self._server.server_close()

    def _most(self, payload: dict[str, Any]) -> float:
        """The most this call can cost: no caching, longest answer, peak price."""
        size = len(json.dumps(payload["messages"], ensure_ascii=False).encode())
        usage = {
            "prompt_tokens": size // 2,
            "completion_tokens": payload["max_tokens"],
        }
        return cost_of(usage, payload["model"], peak=True)

    def _reserve(self, amount: float) -> str | None:
        """Set money aside, or say why the call may not be made."""
        with self._lock:
            if not self.stopped and self.spent + self._reserved + amount > self.cap:
                self.stopped = (
                    f"spending cap: ${self.spent:.2f} of ${self.cap:.2f} is spent and "
                    f"the next call could cost ${amount:.2f}"
                )
            if self.stopped:
                return self.stopped
            self._reserved += amount
            return None

    def _settle(self, reserved: float, record: dict[str, Any]) -> None:
        with self._lock:
            self._reserved -= reserved
            self.spent += record["cost"]
            add_line(self.log, record)

    def _send_once(self, payload: dict[str, Any], label: dict[str, str]) -> Reply:
        most = self._most(payload)
        refusal = self._reserve(most)
        if refusal:
            return 402, {"error": refusal}
        started = datetime.now(timezone.utc)
        clock = time.monotonic()
        try:
            status, body = self.upstream(payload)
        except requests.RequestException as exc:
            # It may have been answered and billed, so count the most it can cost.
            status, body = 504, {"error": f"{type(exc).__name__}: {exc}"}
            cost, assumed = most, True
        else:
            usage = body.get("usage") or {}
            assumed = status == 200 and "completion_tokens" not in usage
            cost = most if assumed else 0.0
            if status == 200 and not assumed:
                peak = is_peak(started) or is_peak(datetime.now(timezone.utc))
                cost = cost_of(usage, payload["model"], peak)
        choice = (body.get("choices") or [{}])[0]
        self._settle(
            most,
            {
                **label,
                "time": started.isoformat(timespec="seconds"),
                "seconds": round(time.monotonic() - clock, 2),
                "status": status,
                "model": body.get("model"),
                "fingerprint": body.get("system_fingerprint"),
                "finish_reason": choice.get("finish_reason"),
                "usage": body.get("usage"),
                "cost": round(cost, 8),
                "cost_is_assumed": assumed,
                "request": payload,
                "answer": choice.get("message"),
                "error": body.get("error"),
            },
        )
        if status in (401, 402):
            # A wrong key or an empty account. Nothing after this can work.
            self.stopped = f"the provider refused with {status}: {body.get('error')}"
        return status, body

    def send(self, request: dict[str, Any]) -> Reply:
        """Pass one call on, trying again if the provider is busy."""
        payload, label = self.settings.apply(request), dict(self.label)
        for attempt in range(1, _TRIES + 1):
            status, body = self._send_once(payload, label)
            if status not in _BUSY or attempt == _TRIES:
                break
            time.sleep(self.retry_wait * attempt)
        return status, body

    def _handler(self) -> type[BaseHTTPRequestHandler]:
        gateway = self

        class Handler(BaseHTTPRequestHandler):
            """Reads one request and returns the reply."""

            def do_POST(self) -> None:  # pylint: disable=invalid-name
                """Pass a chat completion on."""
                size = int(self.headers.get("Content-Length", "0"))
                status, body = gateway.send(json.loads(self.rfile.read(size)))
                data = json.dumps(body).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def log_message(self, *_args: object) -> None:
                """The calls are logged to the file instead."""

        return Handler
