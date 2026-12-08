"""Opt-in, metadata-only HTTP export. No SDKs, payload capture, or implicit dotenv reads."""
from __future__ import annotations

import atexit
import json
import math
import os
import queue
import re
import threading
import time
import urllib.request
import uuid
from datetime import datetime, timezone
from urllib.parse import urlsplit

TOKENS = ("input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens", "reasoning_tokens")
LABELS = ("record_id", "api_request_id", "session_id", "turn_id", "task_id", "profile", "provider", "model")
_LABEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:@+\-]{0,199}\Z")
_DSN_HOST = re.compile(r"(?:[a-z0-9-]+\.)+ingest(?:\.us|\.de)?\.sentry\.io\Z")


def _label(value):
    return value if isinstance(value, str) and _LABEL.fullmatch(value) else None


def _job_id(value):
    if not isinstance(value, str):
        return None
    try:
        parsed = uuid.UUID(value)
        return value if parsed.version == 5 and str(parsed) == value else None
    except ValueError:
        return None


def _number(value):
    return value if type(value) is int and value >= 0 else None


def _seconds(value):
    # Bound epoch seconds to datetimes representable on Windows as well as POSIX.
    return value if type(value) in (int, float) and 0 <= value <= 253402300799 and math.isfinite(value) else None


def metadata(record):
    """Rebuild the entire outbound object; never forward even locally sanitized dicts."""
    result = {key: _label(record.get(key)) for key in LABELS}
    result["job_id"] = _job_id(record.get("job_id"))
    for key, allowed in (("outcome", {"success", "failure"}), ("attempt_kind", {"main", "auxiliary"}), ("context_measurement", {"estimated"})):
        value = record.get(key)
        result[key] = value if isinstance(value, str) and value in allowed else None
    for key in ("retry_count", "estimated_input_tokens", "context_limit_tokens"):
        result[key] = _number(record.get(key))
    for key in ("started_at", "ended_at", "api_duration"):
        result[key] = _seconds(record.get(key))
    if result["started_at"] is not None and result["ended_at"] is not None and result["ended_at"] < result["started_at"]:
        result.update(started_at=None, ended_at=None, api_duration=None)
    value = record.get("context_utilization_percent")
    result["context_utilization_percent"] = value if type(value) in (float, int) and math.isfinite(value) and value >= 0 else None
    raw = record.get("usage")
    result["usage"] = {key: _number(raw.get(key)) if isinstance(raw, dict) else None for key in TOKENS}
    result["accounting_basis"] = "observed_not_billed"
    return result


def _timestamp(record):
    value = record.get("occurred_at")
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00")) if isinstance(value, str) else None
        if dt is not None and dt.tzinfo is not None:
            return dt.astimezone(timezone.utc).isoformat()
    except (ValueError, OverflowError):
        pass
    return datetime.now(timezone.utc).isoformat()


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def http_post(url, headers, body, timeout=3):
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")
    with urllib.request.build_opener(_NoRedirect()).open(request, timeout=timeout) as response:
        return response.status


class MetadataExporter:
    """Bounded, nonblocking live queue; synchronous send/flush support verification."""
    def __init__(self, config_loader=None, *, environ=None, transport=http_post, receipt_writer=None):
        self.config_loader = config_loader
        source = os.environ if environ is None else environ
        self.credentials = {key: source.get(key) for key in ("LANGSMITH_API_KEY", "LANGCHAIN_API_KEY", "SENTRY_DSN_HERMES", "SENTRY_DSN")}
        self.transport = transport
        self.receipt_writer = receipt_writer
        self._queue = queue.Queue(maxsize=64)
        self._lock = threading.Lock()
        self._thread = None
        self.dropped = 0
        atexit.register(self.flush)

    def _settings(self):
        try:
            config = self.config_loader() if self.config_loader else {}
            export = config.get("runtime_telemetry", {}).get("export", {})
            return export if isinstance(export, dict) else {}
        except Exception:
            return {}

    def send(self, record):
        if not isinstance(record, dict) or record.get("record_type") != "inference.completed":
            return {}
        settings = self._settings()
        clean = metadata(record)
        record_id = clean["record_id"]
        if not record_id:
            return {}
        event_id = uuid.uuid5(uuid.NAMESPACE_URL, "hermes-runtime-telemetry:" + record_id)
        stamp = _timestamp(record)
        results = {}
        for service in ("langsmith", "sentry"):
            options = settings.get(service, {})
            if not isinstance(options, dict) or options.get("enabled") is not True:
                continue
            result = {"status": "unconfigured", "event_id": str(event_id) if service == "langsmith" else event_id.hex}
            results[service] = result
            try:
                if service == "langsmith":
                    key = self.credentials.get("LANGSMITH_API_KEY") or self.credentials.get("LANGCHAIN_API_KEY")
                    project = _label(options.get("project"))
                    if not key or not project:
                        continue
                    url = "https://api.smith.langchain.com/runs"
                    headers = {"Content-Type": "application/json", "x-api-key": key}
                    start_time = end_time = stamp
                    if clean["started_at"] is not None and clean["ended_at"] is not None:
                        start_time = datetime.fromtimestamp(clean["started_at"], timezone.utc).isoformat()
                        end_time = datetime.fromtimestamp(clean["ended_at"], timezone.utc).isoformat()
                    payload = {"id": str(event_id), "name": "hermes.runtime.inference", "run_type": "llm", "session_name": project, "start_time": start_time, "end_time": end_time, "inputs": {}, "outputs": {}, "extra": {"metadata": clean}}
                    # CanonicalUsage excludes cache buckets from input_tokens;
                    # native prompt_tokens includes them. Reasoning is already
                    # part of output_tokens and must not be added again.
                    usage = clean["usage"]
                    inputs = [usage[key] for key in ("input_tokens", "cache_read_tokens", "cache_write_tokens")]
                    prompt = sum(value or 0 for value in inputs) if any(value is not None for value in inputs) else None
                    completion = usage["output_tokens"]
                    if prompt is not None:
                        payload["prompt_tokens"] = prompt
                    if completion is not None:
                        payload["completion_tokens"] = completion
                    if prompt is not None and completion is not None:
                        payload["total_tokens"] = prompt + completion
                    body = json.dumps(payload, allow_nan=False).encode("utf-8")
                else:
                    dsn = self.credentials.get("SENTRY_DSN_HERMES") or self.credentials.get("SENTRY_DSN")
                    parsed = urlsplit(dsn or "")
                    project = parsed.path.strip("/")
                    public_key = parsed.username
                    if parsed.scheme != "https" or not _DSN_HOST.fullmatch(parsed.hostname or "") or parsed.port not in (None, 443) or parsed.password or parsed.query or parsed.fragment or not project.isdigit() or not public_key or not re.fullmatch(r"[a-fA-F0-9]{32}", public_key):
                        continue
                    url = "https://" + parsed.hostname + "/api/" + project + "/envelope/"
                    headers = {"Content-Type": "application/x-sentry-envelope", "X-Sentry-Auth": "Sentry sentry_version=7,sentry_key=" + public_key + ",sentry_client=hermes-runtime-telemetry/1.1"}
                    payload = {"event_id": event_id.hex, "timestamp": stamp, "platform": "python", "level": "info", "logger": "hermes.runtime.telemetry", "message": "hermes.runtime.inference", "environment": "hermes-runtime", "fingerprint": ["hermes.runtime.inference"], "tags": {key: clean[key] for key in ("profile", "provider", "model", "outcome") if clean[key] is not None}, "contexts": {"runtime_telemetry": clean}}
                    body = (json.dumps({"event_id": event_id.hex}) + "\n" + json.dumps({"type": "event"}) + "\n" + json.dumps(payload, allow_nan=False) + "\n").encode("utf-8")
                status = self.transport(url, headers, body, timeout=3)
                result["status"] = "accepted" if type(status) is int and 200 <= status < 300 else "rejected"
                result["http_status"] = status if type(status) is int else None
            except Exception:
                # Exception strings can contain credential-bearing URLs; never retain them.
                result["status"] = "failed"
        return results

    def submit(self, record):
        if record.get("record_type") != "inference.completed":
            return
        settings = self._settings()
        if not any(isinstance(settings.get(key), dict) and settings[key].get("enabled") is True for key in ("langsmith", "sentry")):
            return
        # Queue only reconstructed metadata, not original hook dictionaries.
        clean = metadata(record)
        clean.update(record_type="inference.completed", occurred_at=_timestamp(record))
        with self._lock:
            try:
                self._queue.put_nowait(clean)
            except queue.Full:
                self.dropped += 1
                return
            if self._thread is None or not self._thread.is_alive():
                self._thread = threading.Thread(target=self._drain, daemon=True, name="metadata-export")
                self._thread.start()

    def _drain(self):
        deadline = time.monotonic() + 90
        while time.monotonic() < deadline:
            with self._lock:
                try:
                    record = self._queue.get_nowait()
                except queue.Empty:
                    self._thread = None
                    return
            try:
                result = self.send(record)
                if self.receipt_writer:
                    self.receipt_writer({"record_type": "export.delivery", "record_id": uuid.uuid4().hex, "source_record_id": record["record_id"], "occurred_at": datetime.now(timezone.utc).isoformat(), "results": result})
            except Exception:
                pass
            finally:
                self._queue.task_done()
        with self._lock:
            while True:
                try:
                    self._queue.get_nowait()
                except queue.Empty:
                    break
                self.dropped += 1
                self._queue.task_done()
            self._thread = None

    def flush(self, timeout=7):
        deadline = time.monotonic() + min(max(timeout, 0), 10)
        while self._queue.unfinished_tasks and time.monotonic() < deadline:
            time.sleep(0.01)
        return self._queue.unfinished_tasks == 0
