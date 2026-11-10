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
    if ca_cert and os.path.exists(ca_cert):
        os.environ["SSL_CERT_FILE"] = ca_cert

    def sanitize_sentry_event(event: Dict[str, Any], hint: Any) -> Optional[Dict[str, Any]]:
        """Deep scrub of prompts, instructions, emails, credentials, request headers and PII."""
        sensitive_keywords = ("instruction", "prompt", "token", "password", "email", "secret", "payload", "key", "auth", "credential")
        
        # Strip user and request PII
        event.pop("user", None)
        if "request" in event and isinstance(event["request"], dict):
            event["request"].pop("headers", None)
            event["request"].pop("cookies", None)
            event["request"].pop("query_string", None)
            event["request"].pop("data", None)

        # Scrub breadcrumbs
        if "breadcrumbs" in event and isinstance(event["breadcrumbs"], dict):
            for b in event["breadcrumbs"].get("values", []):
                if isinstance(b, dict):
                    msg = b.get("message", "")
                    if any(s in msg.lower() for s in sensitive_keywords):
                        b["message"] = "[SCRUBBED]"
                    if isinstance(b.get("data"), dict):
                        for k in list(b["data"].keys()):
                            if any(s in k.lower() for s in sensitive_keywords):
                                b["data"][k] = "[SCRUBBED]"

        # Scrub extra payload
        if "extra" in event and isinstance(event["extra"], dict):
            for k in list(event["extra"].keys()):
                if any(s in k.lower() for s in sensitive_keywords):
                    event["extra"][k] = "[SCRUBBED]"

        # Scrub exception values
        if "exception" in event and isinstance(event["exception"], dict):
            for val in event["exception"].get("values", []):
                if isinstance(val, dict) and "value" in val:
                    val_str = str(val["value"])
                    if any(s in val_str.lower() for s in sensitive_keywords):
                        val["value"] = "[SCRUBBED_EXCEPTION_DETAIL]"

        # Scrub logentry
        if "logentry" in event and isinstance(event["logentry"], dict):
            msg = str(event["logentry"].get("message", ""))
            if any(s in msg.lower() for s in sensitive_keywords):
                event["logentry"]["message"] = "[SCRUBBED_LOG_MESSAGE]"

        return event

    sentry_dsn = os.environ.get("SENTRY_DSN_HERMES")
    if sentry_dsn:
        sentry_sdk.init(
            dsn=sentry_dsn,
            traces_sample_rate=0.2,  # Sampled production tracing
            ca_certs=ca_cert if (ca_cert and os.path.exists(ca_cert)) else None,
            environment=os.environ.get("HERMES_ENV") or ("development" if IS_WINDOWS else "production"),
            release=os.environ.get("SENTRY_RELEASE") or os.environ.get("HERMES_RELEASE") or "ziaflow-hermes@1.0.0",
            send_default_pii=False,
            include_local_variables=False,
            max_request_body_size="never",
            before_send=sanitize_sentry_event,
        )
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
                scope.set_tag("task_id", task_id)
                scope.set_tag("correlation_id", task_id)
                scope.set_tag("source_agent", source)
                scope.set_tag("target_agent", target)
                scope.set_tag("handoff_type", handoff_type)
                sentry_sdk.capture_message(
                    "Agent handoff failed",
                    level="error"
                )
        except Exception:
            pass

    return record["id"]

def build_observability_env(task_id: str, profile: str) -> Dict[str, str]:
    """Correlates child traces without placing prompts or outputs in metadata."""
    env = os.environ.copy()
    try:
        metadata = json.loads(env.get("LANGSMITH_METADATA", "{}"))
    except (TypeError, json.JSONDecodeError):
        metadata = {}
    if not isinstance(metadata, dict):
        metadata = {}
    metadata.update({"correlation_id": task_id, "profile": profile})
    env["LANGSMITH_METADATA"] = json.dumps(metadata)
    env["SENTRY_CORRELATION_ID"] = task_id
    return env


def run_hermes_task(task_id: str, profile: str, prompt: str, timeout: int = DEFAULT_TIMEOUT_SECONDS) -> Dict[str, Any]:
    """Executes a turn on a designated Hermes profile with strict timeout & exit-code enforcement."""
    cmd = [
        HERMES_BIN,
        "-p", profile,
        "chat",
        "-q", prompt,
        "--max-turns", str(DEFAULT_MAX_TURNS)
    ]
    start_time = time.time()
    try:
        use_shell = IS_WINDOWS and HERMES_BIN.lower().endswith(".cmd")
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            shell=use_shell,
            env=build_observability_env(task_id, profile)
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

def run_orca_task(command: str, worktree: Optional[str] = None, timeout: int = DEFAULT_TIMEOUT_SECONDS) -> Dict[str, Any]:
    """Dispatches a task to Orca CLI without shell=True execution risks."""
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
    timeout: int = DEFAULT_TIMEOUT_SECONDS
) -> Dict[str, Any]:
    """Unified dispatch pipeline with state audit and deterministic circuit breakers."""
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
        result = run_hermes_task(task_id=task_id, profile=profile_or_target, prompt=instruction, timeout=timeout)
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
        payload={"success": result.get("success"), "exit_code": result.get("exit_code"), "duration": result.get("duration")},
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
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT_SECONDS, help="Timeout in seconds")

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
