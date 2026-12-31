import math
import os
import uuid

try:
    import sentry_sdk
except ImportError:  # The runtime must still start without observability extras.
    sentry_sdk = None


_TOKEN_USAGE_KEYS = {
    "input_tokens", "output_tokens", "cache_tokens", "cached_tokens",
    "cache_read_tokens", "cache_write_tokens", "total_tokens",
    "prompt_tokens", "completion_tokens",
}
_CORRELATION_KEYS = {"job", "job_id", "profile", "runtime", "release", "environment"}
_SAFE_TEXT_KEYS = _CORRELATION_KEYS | {
    "category", "event_id", "exclusive_time", "handled", "level", "logger",
    "mechanism", "module", "op", "parent_span_id", "platform", "span_id",
    "start_timestamp", "status", "synthetic", "timestamp", "trace_id", "type",
}
_REDACTED_TEXT_KEYS = {"description", "error", "message", "name", "transaction", "value"}
_SENSITIVE_KEY_PARTS = {
    "api_key", "auth", "authorization", "body", "content", "cookie", "credential", "email",
    "input", "output", "password", "payload", "prompt", "request",
    "response", "secret", "token", "user",
}


def _key(value):
    return str(value).lower().replace("-", "_").replace(".", "_")


def _canonical_job_id(value):
    if not isinstance(value, str):
        return False
    try:
        parsed = uuid.UUID(value)
        return parsed.version == 5 and str(parsed) == value
    except ValueError:
        return False


def _scrub(value, parent_key=""):
    if isinstance(value, dict):
        clean = {}
        for raw_key, item in value.items():
            key = _key(raw_key)
            if key in {"job", "job_id"}:
                if _canonical_job_id(item):
                    clean[raw_key] = item
                continue
            is_token_usage = any(key == token or key.endswith(f"_{token}") for token in _TOKEN_USAGE_KEYS)
            if is_token_usage and isinstance(item, (int, float)) and not isinstance(item, bool):
                if math.isfinite(item):
                    clean[raw_key] = item
                continue
            if any(part in key for part in _SENSITIVE_KEY_PARTS):
                continue
            if isinstance(item, (dict, list, tuple)):
                clean[raw_key] = _scrub(item, key)
            elif key in _SAFE_TEXT_KEYS and not (isinstance(item, float) and not math.isfinite(item)):
                clean[raw_key] = item
            elif key in _REDACTED_TEXT_KEYS:
                clean[raw_key] = "[REDACTED]"
        return clean
    if isinstance(value, (list, tuple)):
        return [_scrub(item, parent_key) for item in value if isinstance(item, (dict, list, tuple))]
    return value if parent_key in _SAFE_TEXT_KEYS else "[REDACTED]"


def scrub_event(event, _hint):
    """Keep structural telemetry and numeric usage while removing content and identity."""
    return _scrub(event)


if sentry_sdk and (dsn := os.getenv("SENTRY_DSN_HERMES")):
    options = {
        "dsn": dsn,
        "send_default_pii": False,
        "include_local_variables": False,
        "max_request_body_size": "never",
        "traces_sample_rate": 0,
        "data_collection": {"gen_ai": {"inputs": False, "outputs": False}},
        "before_send": scrub_event,
        "before_send_transaction": scrub_event,
    }
    if environment := os.getenv("HERMES_ENV"):
        options["environment"] = environment
    if release := os.getenv("SENTRY_RELEASE") or os.getenv("HERMES_RELEASE"):
        options["release"] = release
    tags = {
        key: value for key, name in (
            ("job", "HERMES_JOB_ID"), ("profile", "HERMES_PROFILE"), ("runtime", "HERMES_RUNTIME")
        ) if (value := os.getenv(name)) and (key != "job" or _canonical_job_id(value))
    }
    if tags:
        options["initial_scope"] = {"tags": tags}
    sentry_sdk.init(**options)
