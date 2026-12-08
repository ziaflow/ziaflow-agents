"""Metadata-only, fail-open Hermes runtime telemetry."""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import threading
import time
import uuid
from collections import OrderedDict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

SCHEMA = "ziaflow.runtime_telemetry"
SCHEMA_VERSION = 1
MAX_RECORD_BYTES = 16_384
MAX_PENDING_ATTEMPTS = 4_096
PENDING_TTL_SECONDS = 3_600
_PROCESS_TAG = f"{os.getpid()}-{uuid.uuid4().hex[:8]}"
_APPEND_LOCK = threading.Lock()
_UNSAFE_TEXT = re.compile(r"[\x00-\x1f\x7f]")
_WINDOWS_PATH = re.compile(r"^[A-Za-z]:[\\/]")
_IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_MAIN_FAILURE_REASONS = frozenset(
    {
        "auth",
        "auth_permanent",
        "billing",
        "rate_limit",
        "upstream_rate_limit",
        "upstream_blocked",
        "overloaded",
        "server_error",
        "timeout",
        "ssl_cert_verification",
        "context_overflow",
        "payload_too_large",
        "image_too_large",
        "image_corrupt",
        "model_not_found",
        "provider_policy_blocked",
        "data_policy_denied",
        "content_policy_blocked",
        "model_entitlement",
        "incomplete_response",
        "format_error",
        "role_alternation",
        "invalid_encrypted_content",
        "multimodal_tool_content_unsupported",
        "reasoning_mandatory",
        "thinking_signature",
        "long_context_tier",
        "oauth_long_context_beta_forbidden",
        "llama_cpp_grammar_pattern",
        "unknown",
        "invalid_response",
    }
)


def _dispatcher_job_id() -> str | None:
    """Only the dispatcher's canonical UUIDv5 claim identifier is correlation metadata."""
    value = os.environ.get("HERMES_JOB_ID", "")
    try:
        parsed = uuid.UUID(value)
        return value if parsed.version == 5 and str(parsed) == value else None
    except (ValueError, AttributeError):
        return None


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def _integer(value: Any, *, positive: bool = False) -> int | None:
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    if value < (1 if positive else 0):
        return None
    return value


def _boolean(value: Any) -> bool | None:
    return value if isinstance(value, bool) else None


def _seconds(value: Any) -> float | int | None:
    # Bound epoch seconds to datetimes representable on Windows as well as POSIX.
    return value if type(value) in (int, float) and 0 <= value <= 253402300799 and math.isfinite(value) else None


def _label(value: Any, limit: int = 200) -> str | None:
    """Accept bounded scalar labels, never URLs, paths, objects, or stringified payloads."""
    if not isinstance(value, str):
        return None
    value = value.strip()
    if not value or len(value) > limit or _UNSAFE_TEXT.search(value):
        return None
    if "://" in value or value.startswith(("/", "\\", "~")) or _WINDOWS_PATH.match(value):
        return None
    return value


def _identifier(value: Any, limit: int = 100) -> str | None:
    value = _label(value, limit)
    return value if value and _IDENTIFIER.fullmatch(value) else None


def _main_failure_reason(value: Any) -> str | None:
    return value if value in _MAIN_FAILURE_REASONS else None


def _profile_name(home: Path, resolver: Callable[[Path], Any] | None) -> str | None:
    try:
        resolved = resolver(home) if resolver else None
    except Exception:
        resolved = None
    return _label(resolved, 64) or _label(home.name, 64)


def _configured_auto_load(loader: Callable[[], Any] | None) -> list[str] | None:
    """Read only skills.auto_load. None means the config could not be read."""
    if loader is None:
        return None
    try:
        config = loader()
    except Exception:
        return None
    if not isinstance(config, dict):
        return None
    skills = config.get("skills")
    if skills is None:
        return []
    if not isinstance(skills, dict):
        return None
    raw = skills.get("auto_load")
    if raw is None:
        return []
    if not isinstance(raw, list):
        return None
    names: list[str] = []
    for item in raw:
        name = _label(item, 200)
        if name and name not in names:
            names.append(name)
    return names


class JsonlWriter:
    """One daily file per process avoids shared-file races between Hermes workers."""

    def __init__(self, home_provider: Callable[[], Path]):
        self._home_provider = home_provider

    def append(self, record: dict[str, Any]) -> bool:
        try:
            encoded = json.dumps(record, separators=(",", ":"), sort_keys=True, ensure_ascii=True).encode("utf-8")
            if len(encoded) + 1 > MAX_RECORD_BYTES:
                return False
            home = Path(self._home_provider())
            directory = home / "logs" / "runtime-telemetry"
            day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
            path = directory / f"runtime-{day}-{_PROCESS_TAG}.jsonl"
            with _APPEND_LOCK:
                directory.mkdir(parents=True, exist_ok=True)
                fd = os.open(path, os.O_APPEND | os.O_CREAT | os.O_WRONLY, 0o600)
                try:
                    os.write(fd, encoded + b"\n")
                finally:
                    os.close(fd)
            return True
        except Exception:
            return False


class RuntimeTelemetry:
    def __init__(
        self,
        home_provider: Callable[[], Path],
        profile_resolver: Callable[[Path], Any] | None = None,
        config_loader: Callable[[], Any] | None = None,
        *,
        clock: Callable[[], float] = time.monotonic,
        exporter: Any = None,
    ):
        self._home_provider = home_provider
        self._profile_resolver = profile_resolver
        self._config_loader = config_loader
        self._clock = clock
        self._writer = JsonlWriter(home_provider)
        self._exporter = exporter
        self._instance_nonce = uuid.uuid4().hex
        self._pending: OrderedDict[str, dict[str, Any]] = OrderedDict()
        self._lock = threading.Lock()

    @classmethod
    def from_hermes(cls) -> "RuntimeTelemetry":
        from hermes_constants import get_hermes_home, profile_name_for_home
        from hermes_cli.config import load_config_readonly
        from .exporters import MetadataExporter

        telemetry = cls(get_hermes_home, profile_name_for_home, load_config_readonly)
        telemetry._exporter = MetadataExporter(
            load_config_readonly, receipt_writer=telemetry._writer.append
        )
        return telemetry

    def _identity(self) -> tuple[Path, str | None]:
        home = Path(self._home_provider())
        return home, _profile_name(home, self._profile_resolver)

    def _base(self, record_type: str, profile: str | None) -> dict[str, Any]:
        return {
            "schema": SCHEMA,
            "schema_version": SCHEMA_VERSION,
            "record_id": uuid.uuid4().hex,
            "record_type": record_type,
            "occurred_at": _utc_now(),
            "profile": profile,
            "job_id": _dispatcher_job_id(),
        }

    def _attempt_key(
        self,
        kind: str,
        source_id: str | None,
        retry: int | None,
        kwargs: dict[str, Any],
        home: Path,
        profile: str | None,
    ) -> str:
        identity = hashlib.sha256(f"{home.resolve()}\x1f{profile or ''}".encode("utf-8")).hexdigest()
        parts = (
            self._instance_nonce,
            identity,
            kind,
            source_id or "",
            str(retry) if retry is not None else "unknown",
            _label(kwargs.get("session_id"), 200) or "",
            _label(kwargs.get("turn_id"), 200) or "",
            str(kwargs.get("started_at")) if isinstance(kwargs.get("started_at"), (int, float)) else "",
        )
        return "rt-" + hashlib.sha256("\x1f".join(parts).encode("utf-8")).hexdigest()[:32]

    def _prune_locked(self) -> None:
        cutoff = self._clock() - PENDING_TTL_SECONDS
        while self._pending and next(iter(self._pending.values()))["saved_at"] < cutoff:
            self._pending.popitem(last=False)
        while len(self._pending) > MAX_PENDING_ATTEMPTS:
            self._pending.popitem(last=False)

    def _start(self, kind: str, kwargs: dict[str, Any]) -> None:
        try:
            home, profile = self._identity()
            source_id = _label(kwargs.get("api_request_id"), 300)
            retry = _integer(kwargs.get("retry_count"))
            attempt_id = self._attempt_key(kind, source_id, retry, kwargs, home, profile)
            pending = {
                "saved_at": self._clock(),
                "correlation_started_at": (
                    kwargs.get("started_at") if isinstance(kwargs.get("started_at"), (int, float)) else None
                ),
                "api_request_id": attempt_id,
                "source_api_request_id": source_id,
                "attempt_kind": kind,
                "aux_task": _label(kwargs.get("aux_task"), 100) if kind == "auxiliary" else None,
                "session_id": _label(kwargs.get("session_id"), 200),
                "turn_id": _label(kwargs.get("turn_id"), 200),
                "task_id": _label(kwargs.get("task_id"), 200),
                "provider": _label(kwargs.get("provider"), 100),
                "model": _label(kwargs.get("model"), 200),
                "retry_count": retry,
                "estimated_input_tokens": _integer(kwargs.get("approx_input_tokens")),
            }
            with self._lock:
                self._prune_locked()
                self._pending[attempt_id] = pending
                self._pending.move_to_end(attempt_id)
                self._prune_locked()
            record = self._base("inference.started", profile)
            record.update(
                {
                    key: value
                    for key, value in pending.items()
                    if key not in {"saved_at", "correlation_started_at"}
                }
            )
            record.update(
                context_measurement="estimated" if pending["estimated_input_tokens"] is not None else None,
                context_limit_tokens=None,
                context_utilization_percent=None,
            )
            self._writer.append(record)
        except Exception:
            return

    def _take_pending(
        self, kind: str, kwargs: dict[str, Any], home: Path, profile: str | None
    ) -> dict[str, Any]:
        source_id = _label(kwargs.get("api_request_id"), 300)
        retry = _integer(kwargs.get("retry_count"))
        session_id = _label(kwargs.get("session_id"), 200)
        turn_id = _label(kwargs.get("turn_id"), 200)
        started_at = kwargs.get("started_at") if isinstance(kwargs.get("started_at"), (int, float)) else None
        with self._lock:
            self._prune_locked()
            matches = [
                (key, value)
                for key, value in self._pending.items()
                if value["attempt_kind"] == kind
                and value["source_api_request_id"] == source_id
                and (retry is None or value["retry_count"] == retry)
                and value["session_id"] == session_id
                and value["turn_id"] == turn_id
                and (started_at is None or value["correlation_started_at"] == started_at)
                and (kind != "auxiliary" or value["aux_task"] == _label(kwargs.get("aux_task"), 100))
            ]
            if matches:
                key, pending = matches[-1]
                del self._pending[key]
                return pending
        attempt_id = self._attempt_key(kind, source_id, retry, kwargs, home, profile)
        return {
            "saved_at": self._clock(),
            "correlation_started_at": started_at,
            "api_request_id": attempt_id,
            "source_api_request_id": source_id,
            "attempt_kind": kind,
            "aux_task": _label(kwargs.get("aux_task"), 100) if kind == "auxiliary" else None,
            "session_id": _label(kwargs.get("session_id"), 200),
            "turn_id": _label(kwargs.get("turn_id"), 200),
            "task_id": _label(kwargs.get("task_id"), 200),
            "provider": _label(kwargs.get("provider"), 100),
            "model": _label(kwargs.get("model"), 200),
            "retry_count": retry,
            "estimated_input_tokens": None,
        }

    @staticmethod
    def _usage(raw: Any) -> dict[str, int | None]:
        fields = ("input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens", "reasoning_tokens")
        if not isinstance(raw, dict):
            return {field: None for field in fields}
        normalized = "prompt_tokens" in raw and "total_tokens" in raw
        result: dict[str, int | None] = {}
        for field in fields:
            value = _integer(raw.get(field))
            if normalized and value == 0:
                value = None
            result[field] = value
        return result

    def _finish(self, kind: str, outcome: str, kwargs: dict[str, Any]) -> None:
        try:
            home, profile = self._identity()
            pending = self._take_pending(kind, kwargs, home, profile)
            context_limit = _integer(kwargs.get("context_length"), positive=True)
            estimate = pending["estimated_input_tokens"]
            utilization = round(estimate * 100 / context_limit, 4) if estimate is not None and context_limit else None
            record = self._base("inference.completed", profile)
            record.update(
                {
                    key: value
                    for key, value in pending.items()
                    if key not in {"saved_at", "correlation_started_at"}
                }
            )
            record.update(
                outcome=outcome,
                started_at=_seconds(kwargs.get("started_at", pending["correlation_started_at"])),
                ended_at=_seconds(kwargs.get("ended_at")),
                api_duration=_seconds(kwargs.get("api_duration")),
                retryable=_boolean(kwargs.get("retryable")),
                status_code=_integer(kwargs.get("status_code")),
                error_type=(
                    _identifier((kwargs.get("error") or {}).get("type"), 100)
                    if isinstance(kwargs.get("error"), dict)
                    else _identifier(kwargs.get("error_type"), 100)
                ),
                failure_reason=_main_failure_reason(kwargs.get("reason")) if kind == "main" else None,
                usage=self._usage(kwargs.get("usage")),
                context_measurement="estimated" if estimate is not None else None,
                context_limit_tokens=context_limit,
                context_utilization_percent=utilization,
            )
            if self._writer.append(record) and self._exporter is not None:
                self._exporter.submit(record)
        except Exception:
            return

    def pre_api_request(self, **kwargs: Any) -> None:
        self._start("main", kwargs)

    def on_session_end(self, **kwargs: Any) -> None:
        """Best-effort bounded drain on runtimes that emit session-end hooks."""
        if self._exporter is not None:
            try:
                self._exporter.flush(timeout=8.0)
            except Exception:
                pass

    def post_api_request(self, **kwargs: Any) -> None:
        self._finish("main", "success", kwargs)

    def api_request_error(self, **kwargs: Any) -> None:
        self._finish("main", "failure", kwargs)

    def pre_auxiliary_call(self, **kwargs: Any) -> None:
        self._start("auxiliary", kwargs)

    def post_auxiliary_call(self, **kwargs: Any) -> None:
        outcome = "failure" if _identifier(kwargs.get("error_type"), 100) else "success"
        self._finish("auxiliary", outcome, kwargs)

    def on_skill_lifecycle(self, **kwargs: Any) -> None:
        try:
            _home, profile = self._identity()
            action = _label(kwargs.get("action"), 50)
            name = _label(kwargs.get("skill_name"), 200)
            configured = _configured_auto_load(self._config_loader)
            if not action or not name:
                return
            session_id = _label(kwargs.get("session_id"), 200)
            if action != "loaded":
                load_kind = None
            elif session_id:
                load_kind = "session_correlated_load"
            elif configured is not None and name in configured:
                load_kind = "configured_startup_injection_candidate"
            else:
                load_kind = "observed_load_unknown"
            record = self._base("skill.lifecycle", profile)
            record.update(
                action=action,
                skill_name=name,
                provenance=_label(kwargs.get("provenance"), 50),
                session_id=session_id,
                task_id=_label(kwargs.get("task_id"), 200),
                configured_auto_load=configured,
                load_kind=load_kind,
                attribution_basis="inferred" if action == "loaded" else None,
                use_count=_integer(kwargs.get("use_count")),
                reused=_boolean(kwargs.get("reused")),
                reuse_after_patch=_boolean(kwargs.get("reuse_after_patch")),
            )
            self._writer.append(record)
        except Exception:
            return
