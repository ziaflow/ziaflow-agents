#!/usr/bin/env python3
"""
Ziaflow Cross-Agent Dispatch & Circuit Breaker Bridge
Coordinates invocation, state logging, timeouts, and circuit breaking across Hermes, Antigravity, and Orca.
Cross-platform: Windows and Linux (GCP VM).
"""

from __future__ import annotations

import sys
import os
import json
import math
import time
import uuid
import shlex
import shutil
import platform
import subprocess
import argparse
import urllib.request
import urllib.error
from typing import Dict, Any, Optional

IS_WINDOWS = platform.system() == "Windows"
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Optional Sentry Monitoring Integration with PII Scrubbing
try:
    import sentry_sdk
    ca_cert = r"C:\Users\jerem\AppData\Roaming\gcloud\roots.pem" if IS_WINDOWS else None

    def sanitize_sentry_event(event: Dict[str, Any], hint: Any) -> Optional[Dict[str, Any]]:
        """Keep structural telemetry and numeric usage while removing content and identity."""
        token_keys = {
            "input_tokens", "output_tokens", "cache_tokens", "cached_tokens",
            "cache_read_tokens", "cache_write_tokens", "total_tokens",
            "prompt_tokens", "completion_tokens",
        }
        correlation_keys = {"job", "job_id", "profile", "runtime", "release", "environment"}
        safe_text_keys = correlation_keys | {
            "category", "event_id", "exclusive_time", "handled", "level", "logger",
            "mechanism", "module", "op", "parent_span_id", "platform", "span_id",
            "start_timestamp", "status", "synthetic", "timestamp", "trace_id", "type",
        }
        redacted_text_keys = {"description", "error", "message", "name", "transaction", "value"}
        sensitive_parts = {
            "api_key", "auth", "authorization", "body", "content", "cookie", "credential", "email",
            "input", "output", "password", "payload", "prompt", "request",
            "response", "secret", "token", "user",
        }

        def scrub(value: Any, parent_key: str = "") -> Any:
            if isinstance(value, dict):
                clean = {}
                for raw_key, item in value.items():
                    key = str(raw_key).lower().replace("-", "_").replace(".", "_")
                    is_token_usage = any(key == token or key.endswith(f"_{token}") for token in token_keys)
                    if is_token_usage and isinstance(item, (int, float)) and not isinstance(item, bool):
                        if math.isfinite(item):
                            clean[raw_key] = item
                        continue
                    if any(part in key for part in sensitive_parts):
                        continue
                    if isinstance(item, (dict, list, tuple)):
                        clean[raw_key] = scrub(item, key)
                    elif key in safe_text_keys and not (isinstance(item, float) and not math.isfinite(item)):
                        clean[raw_key] = item
                    elif key in redacted_text_keys:
                        clean[raw_key] = "[REDACTED]"
                return clean
            if isinstance(value, (list, tuple)):
                return [scrub(item, parent_key) for item in value if isinstance(item, (dict, list, tuple))]
            return value if parent_key in safe_text_keys else "[REDACTED]"

        return scrub(event)

    sentry_dsn = os.environ.get("SENTRY_DSN_HERMES")
    if sentry_dsn:
        sentry_options = dict(
            dsn=sentry_dsn,
            traces_sample_rate=0.2,  # Sampled production tracing
            ca_certs=ca_cert if (ca_cert and os.path.exists(ca_cert)) else None,
            send_default_pii=False,
            include_local_variables=False,
            max_request_body_size="never",
            data_collection={"gen_ai": {"inputs": False, "outputs": False}},
            before_send=sanitize_sentry_event,
            before_send_transaction=sanitize_sentry_event,
        )
        if environment := os.environ.get("HERMES_ENV"):
            sentry_options["environment"] = environment
        if release := os.environ.get("SENTRY_RELEASE") or os.environ.get("HERMES_RELEASE"):
            sentry_options["release"] = release
        tags = {
            key: value for key, name in (
                ("job", "HERMES_JOB_ID"), ("profile", "HERMES_PROFILE"), ("runtime", "HERMES_RUNTIME")
            ) if (value := os.environ.get(name))
        }
        if tags:
            sentry_options["initial_scope"] = {"tags": tags}
        sentry_sdk.init(**sentry_options)
    else:
        sentry_sdk = None
except Exception:
    sentry_sdk = None

# Constants & Cross-Platform Paths
DEFAULT_TIMEOUT_SECONDS = 90
DEFAULT_MAX_TURNS = 3
MAX_TOTAL_ATTEMPTS = 2

DEFAULT_HERMES_BIN = (
    os.path.expanduser(r"~\AppData\Local\hermes\bin\hermes.cmd")
    if IS_WINDOWS
    else "/usr/local/bin/hermes"
)
HERMES_BIN = os.environ.get("HERMES_BIN", shutil.which("hermes") or DEFAULT_HERMES_BIN)

DEFAULT_DB_DIR = (
    os.path.expanduser(r"~\AppData\Local\hermes\data")
    if IS_WINDOWS
    else "/root/.hermes/data"
)
LOCAL_DB_DIR = os.environ.get("HERMES_DATA_DIR", DEFAULT_DB_DIR)

def validate_timeout(timeout: float) -> float:
    """Reject unsafe overrides before any worker process can be created."""
    if isinstance(timeout, bool):
        raise ValueError("timeout must be a positive finite number no greater than 90 seconds")
    try:
        value = float(timeout)
    except (TypeError, ValueError) as exc:
        raise ValueError("timeout must be a positive finite number no greater than 90 seconds") from exc
    if not math.isfinite(value) or value <= 0 or value > DEFAULT_TIMEOUT_SECONDS:
        raise ValueError("timeout must be a positive finite number no greater than 90 seconds")
    return value


def get_supabase_client_config() -> tuple[Optional[str], Optional[str]]:
    """Loads scoped Supabase credentials from environment or agent repository .env."""
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY") or os.environ.get("SUPABASE_KEY")
    if not url or not key:
        env_path = os.path.join(REPO_ROOT, ".env")
        if os.path.exists(env_path):
            with open(env_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line.startswith("SUPABASE_URL="):
                        url = line.split("=", 1)[1].strip('"').strip("'")
                    elif line.startswith("SUPABASE_SERVICE_ROLE_KEY=") or line.startswith("SUPABASE_KEY="):
                        key = line.split("=", 1)[1].strip('"').strip("'")
    return url, key

def record_handoff_state(
    task_id: str,
    source: str,
    target: str,
    handoff_type: str,
    state: str,
    payload: Dict[str, Any],
    error_message: Optional[str] = None
) -> Optional[str]:
    """Logs the handoff transition to Supabase agent_handoffs table (or local fallback)."""
    record = {
        "task_id": task_id,
        "source_agent": source,
        "target_agent": target,
        "handoff_type": handoff_type,
        "state": state,
        "payload": payload,
        "error_message": error_message,
        "updated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    }
    
    url, key = get_supabase_client_config()
    if url and key:
        endpoint = f"{url.rstrip('/')}/rest/v1/agent_handoffs"
        req = urllib.request.Request(
            endpoint,
            data=json.dumps(record).encode("utf-8"),
            headers={
                "apikey": key,
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
                "Prefer": "return=representation"
            },
            method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                if isinstance(data, list) and len(data) > 0:
                    return data[0].get("id")
        except Exception as e:
            sys.stderr.write(f"[WARN] Supabase handoff log failed: {e}. Writing to local disk fallback.\n")

    # Local fallback append-only JSON log
    os.makedirs(LOCAL_DB_DIR, exist_ok=True)
    fallback_file = os.path.join(LOCAL_DB_DIR, "agent_handoffs_local.jsonl")
    record["id"] = str(uuid.uuid4())
    with open(fallback_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")

    # Capture failure to Sentry if active (scrubbed)
    if error_message and sentry_sdk:
        try:
            with sentry_sdk.push_scope() as scope:
                scope.set_tag("job", task_id)
                scope.set_tag("profile", payload.get("profile") or target)
                scope.set_tag("runtime", payload.get("runtime") or target)
                if release := os.environ.get("SENTRY_RELEASE") or os.environ.get("HERMES_RELEASE"):
                    scope.set_tag("release", release)
                if environment := os.environ.get("HERMES_ENV"):
                    scope.set_tag("environment", environment)
                sentry_sdk.capture_message(
                    f"Agent Handoff Failed [{source} -> {target}]: {error_message}",
                    level="error"
                )
        except Exception:
            pass

    return record["id"]

def run_hermes_task(
    profile: str,
    prompt: str,
    timeout: float = DEFAULT_TIMEOUT_SECONDS,
    job_id: Optional[str] = None,
) -> Dict[str, Any]:
    """Executes a turn on a designated Hermes profile with strict timeout & exit-code enforcement."""
    timeout = validate_timeout(timeout)
    if IS_WINDOWS and HERMES_BIN.lower().endswith((".cmd", ".bat")):
        return {
            "success": False,
            "exit_code": 1,
            "output": None,
            "error": "Hermes worker launch rejected: select a native executable, not a .cmd or .bat wrapper.",
            "duration": 0,
        }
    cmd = [
        HERMES_BIN,
        "-p", profile,
        "chat",
        "-q", prompt,
        "--max-turns", str(DEFAULT_MAX_TURNS)
    ]
    child_env = os.environ.copy()
    child_env.update({"HERMES_PROFILE": profile, "HERMES_RUNTIME": "hermes"})
    if job_id is not None:
        child_env["HERMES_JOB_ID"] = str(job_id)
    start_time = time.time()
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            shell=False,
            env=child_env,
        )
        duration = time.time() - start_time
        return {
            "success": proc.returncode == 0,
            "exit_code": proc.returncode,
            "output": proc.stdout.strip(),
            "error": proc.stderr.strip() if proc.returncode != 0 else None,
            "duration": round(duration, 2)
        }
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "exit_code": -1,
            "output": None,
            "error": f"Hermes profile '{profile}' timed out after {timeout} seconds (Circuit Breaker Tripped).",
            "duration": timeout
        }
    except Exception as e:
        return {
            "success": False,
            "exit_code": 1,
            "output": None,
            "error": str(e),
            "duration": time.time() - start_time
        }

def run_orca_task(command: str, worktree: Optional[str] = None, timeout: float = DEFAULT_TIMEOUT_SECONDS) -> Dict[str, Any]:
    """Dispatches a task to Orca CLI without shell=True execution risks."""
    timeout = validate_timeout(timeout)
    orca_bin = shutil.which("orca") or "orca"
    args = [orca_bin]
    if worktree:
        args.extend(["worktree", worktree])

    try:
        cmd_args = shlex.split(command, posix=not IS_WINDOWS)
    except Exception:
        cmd_args = command.split()
    args.extend(cmd_args)

    start_time = time.time()
    try:
        proc = subprocess.run(
            args,
            capture_output=True,
            text=True,
            timeout=timeout,
            shell=False
        )
        duration = time.time() - start_time
        return {
            "success": proc.returncode == 0,
            "exit_code": proc.returncode,
            "output": proc.stdout.strip(),
            "error": proc.stderr.strip() if proc.returncode != 0 else None,
            "duration": round(duration, 2)
        }
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "exit_code": -1,
            "output": None,
            "error": f"Orca task timed out after {timeout} seconds.",
            "duration": timeout
        }
    except Exception as e:
        return {
            "success": False,
            "exit_code": 1,
            "output": None,
            "error": str(e),
            "duration": time.time() - start_time
        }

def run_antigravity_task(
    task_id: str,
    instruction: str,
    worktree: Optional[str] = None,
    timeout: int = DEFAULT_TIMEOUT_SECONDS
) -> Dict[str, Any]:
    """Enqueues and logs a task for local Antigravity execution via Supabase task queue."""
    envelope = {
        "task_id": task_id,
        "idempotency_key": f"{task_id}:ag:{int(time.time())}",
        "target": "antigravity",
        "task_type": "code_engineering",
        "state": "pending",
        "attempt": 0,
        "max_attempts": MAX_TOTAL_ATTEMPTS,
        "payload": {
            "instruction": instruction,
            "worktree": worktree or "default"
        },
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    }

    url, key = get_supabase_client_config()
    if url and key:
        endpoint = f"{url.rstrip('/')}/rest/v1/agent_tasks"
        req = urllib.request.Request(
            endpoint,
            data=json.dumps(envelope).encode("utf-8"),
            headers={
                "apikey": key,
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
                "Prefer": "return=representation"
            },
            method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return {
                    "success": True,
                    "exit_code": 0,
                    "output": f"Task {task_id} successfully enqueued into Supabase agent_tasks queue for Antigravity worker.",
                    "task_envelope": data[0] if data else envelope,
                    "duration": 0.1
                }
        except Exception as e:
            sys.stderr.write(f"[WARN] Failed to enqueue to Supabase agent_tasks: {e}. Writing to local queue fallback.\n")

    # Fallback to local queue file
    os.makedirs(LOCAL_DB_DIR, exist_ok=True)
    queue_file = os.path.join(LOCAL_DB_DIR, "antigravity_queue.jsonl")
    with open(queue_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(envelope) + "\n")

    return {
        "success": True,
        "exit_code": 0,
        "output": f"Task {task_id} enqueued to local Antigravity queue ({queue_file}).",
        "task_envelope": envelope,
        "duration": 0.1
    }

def dispatch(
    task_id: str,
    source_agent: str,
    target_agent: str,
    handoff_type: str,
    profile_or_target: str,
    instruction: str,
    timeout: float = DEFAULT_TIMEOUT_SECONDS
) -> Dict[str, Any]:
    """Unified dispatch pipeline with state audit and deterministic circuit breakers."""
    timeout = validate_timeout(timeout)
    print(f"[*] Dispatching task {task_id}: {source_agent} -> {target_agent} ({handoff_type})")
    
    # 1. Record pending state
    record_handoff_state(
        task_id=task_id,
        source=source_agent,
        target=target_agent,
        handoff_type=handoff_type,
        state="running",
        payload={"instruction": "[RECORDED]", "target": profile_or_target}
    )

    # 2. Execute target runtime
    if target_agent == "hermes":
        result = run_hermes_task(profile=profile_or_target, prompt=instruction, timeout=timeout, job_id=task_id)
    elif target_agent == "orca":
        result = run_orca_task(command=instruction, worktree=profile_or_target, timeout=timeout)
    elif target_agent == "antigravity":
        result = run_antigravity_task(task_id=task_id, instruction=instruction, worktree=profile_or_target, timeout=timeout)
    else:
        result = {
            "success": False,
            "exit_code": 1,
            "error": f"Unsupported target agent '{target_agent}'"
        }

    # 3. Update audit log
    state = "completed" if result.get("success") else "failed"
    record_handoff_state(
        task_id=task_id,
        source=source_agent,
        target=target_agent,
        handoff_type=handoff_type,
        state=state,
        payload={
            "success": result.get("success"),
            "exit_code": result.get("exit_code"),
            "duration": result.get("duration"),
            "profile": profile_or_target,
            "runtime": target_agent,
        },
        error_message=result.get("error")
    )
    
    return result

def main():
    parser = argparse.ArgumentParser(description="Ziaflow Cross-Agent Dispatch Bridge")
    parser.add_argument("--task-id", required=True, help="Task or Issue ID (e.g., ZF-56, issue-49)")
    parser.add_argument("--source", required=True, choices=["hermes", "antigravity", "orca", "system"])
    parser.add_argument("--target", required=True, choices=["hermes", "orca", "antigravity"])
    parser.add_argument("--type", required=True, help="Handoff type (e.g., gui_verification, code_refactor, triage)")
    parser.add_argument("--profile", required=True, help="Target profile or worktree name")
    parser.add_argument("--prompt", required=True, help="Task instruction or command string")
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT_SECONDS, help="Timeout in seconds (0 < timeout <= 90)")

    args = parser.parse_args()
    result = dispatch(
        task_id=args.task_id,
        source_agent=args.source,
        target_agent=args.target,
        handoff_type=args.type,
        profile_or_target=args.profile,
        instruction=args.prompt,
        timeout=args.timeout
    )

    print(json.dumps(result, indent=2))
    sys.exit(0 if result.get("success") else 1)

if __name__ == "__main__":
    main()
