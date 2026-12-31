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
import hashlib
from typing import Dict, Any, Optional

IS_WINDOWS = platform.system() == "Windows"
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Sentry accepts only fixed dispatcher telemetry; all other events are dropped.
def sanitize_sentry_event(event: Dict[str, Any], hint: Any) -> Optional[Dict[str, Any]]:
    if isinstance(hint, dict):
        hint.pop("attachments", None)
    if event.get("message") != "Agent handoff failed":
        return None
    return {"event_id": uuid.uuid4().hex, "message": "Agent handoff failed", "level": "error"}


def sanitize_sentry_log(log: Dict[str, Any], hint: Any) -> Optional[Dict[str, Any]]:
    if log.get("body") != "Agent dispatch lifecycle":
        return None
    attributes = log.get("attributes")
    if not isinstance(attributes, dict):
        attributes = {}
    safe = {}
    for name, allowed in (("dispatch.state", ("running", "queued", "completed", "failed", "other")),
                          ("dispatch.target", ("hermes", "orca", "antigravity", "other"))):
        value = attributes.get(name)
        safe[name] = value if isinstance(value, str) and value in allowed else "other"
    timestamp = log.get("time_unix_nano")
    if type(timestamp) is not int or not 0 < timestamp < 10**20:
        timestamp = time.time_ns()
    return {"body": "Agent dispatch lifecycle", "severity_text": "info", "severity_number": 9,
            "time_unix_nano": timestamp, "trace_id": uuid.uuid4().hex,
            "span_id": None, "attributes": safe}


sentry_logs_enabled = os.environ.get("ZIAFLOW_SENTRY_LOGS") == "1"
try:
    import sentry_sdk
    ca_cert = r"C:\Users\jerem\AppData\Roaming\gcloud\roots.pem" if IS_WINDOWS else None
    if ca_cert and os.path.exists(ca_cert):
        os.environ["SSL_CERT_FILE"] = ca_cert
    sentry_dsn = os.environ.get("SENTRY_DSN_HERMES")
    if sentry_dsn:
        options = {}
        if sentry_logs_enabled:
            from sentry_sdk import logger as sentry_logger
            options = {"enable_logs": True, "before_send_log": sanitize_sentry_log}
        sentry_sdk.init(
            dsn=sentry_dsn,
            default_integrations=False,
            auto_enabling_integrations=False,
            traces_sample_rate=0,
            ca_certs=ca_cert if (ca_cert and os.path.exists(ca_cert)) else None,
            environment="local-dispatcher",
            release="ziaflow-hermes-dispatcher",
            send_default_pii=False,
            include_local_variables=False,
            max_request_body_size="never",
            before_send=sanitize_sentry_event,
            shutdown_timeout=2,
            send_client_reports=False,
            **options,
        )
    else:
        sentry_sdk = None
except Exception:
    sentry_sdk = None


def log_dispatch(state: str, target: str) -> None:
    """Emit only fixed lifecycle labels; never include task content or identifiers."""
    if sentry_sdk and sentry_logs_enabled:
        try:
            sentry_logger.info("Agent dispatch lifecycle", attributes={
                "dispatch.state": state if state in ("running", "queued", "completed", "failed") else "other",
                "dispatch.target": target if target in ("hermes", "orca", "antigravity") else "other",
            })
        except Exception:
            pass

# Constants & Cross-Platform Paths
DEFAULT_TIMEOUT_SECONDS = 90
DEFAULT_MAX_TURNS = 3
MAX_TOTAL_ATTEMPTS = 2

def _validate_timeout(timeout: Any) -> None:
    if isinstance(timeout, bool) or not isinstance(timeout, int):
        raise TypeError("timeout must be an integer")
    if not 1 <= timeout <= DEFAULT_TIMEOUT_SECONDS:
        raise ValueError(f"timeout must be between 1 and {DEFAULT_TIMEOUT_SECONDS} seconds")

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

    # Keep audit details local; Sentry receives only a fixed failure label.
    if error_message and sentry_sdk:
        try:
            sentry_sdk.capture_message("Agent handoff failed", level="error")
        except Exception:
            pass

    return record["id"]

def run_hermes_task(profile: str, prompt: str, timeout: int = DEFAULT_TIMEOUT_SECONDS, job_id: Optional[str] = None) -> Dict[str, Any]:
    """Executes a turn on a designated Hermes profile with strict timeout & exit-code enforcement."""
    _validate_timeout(timeout)
    if IS_WINDOWS and HERMES_BIN.lower().endswith((".cmd", ".bat")):
        return {"success": False, "exit_code": 1, "error": "Hermes requires a native executable on Windows.", "duration": 0}
    cmd = [
        HERMES_BIN,
        "-p", profile,
        "chat",
        "-q", prompt,
        "--max-turns", str(DEFAULT_MAX_TURNS)
    ]
    start_time = time.time()
    try:
        child_env = os.environ.copy()
        child_env.update({"HERMES_PROFILE": profile, "HERMES_RUNTIME": "hermes"})
        if job_id is not None:
            child_env["HERMES_JOB_ID"] = str(job_id)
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
            # A launched child may have performed external work before exiting nonzero.
            "status": "completed" if proc.returncode == 0 else "uncertain",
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
            # subprocess.run errors do not reliably prove that the child never ran.
            "status": "uncertain",
            "exit_code": 1,
            "output": None,
            "error": str(e),
            "duration": time.time() - start_time
        }

def run_orca_task(command: str, worktree: Optional[str] = None, timeout: int = DEFAULT_TIMEOUT_SECONDS) -> Dict[str, Any]:
    """Dispatches a task to Orca CLI without shell=True execution risks."""
    _validate_timeout(timeout)
    orca_bin = shutil.which("orca") or "orca"
    if IS_WINDOWS and orca_bin.lower().endswith((".cmd", ".bat")):
        return {"success": False, "exit_code": 1, "error": "Orca requires a native executable on Windows.", "duration": 0}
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
            # A launched child may have performed external work before exiting nonzero.
            "status": "completed" if proc.returncode == 0 else "uncertain",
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
            # subprocess.run errors do not reliably prove that the child never ran.
            "status": "uncertain",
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
    _validate_timeout(timeout)
    envelope = {
        "task_id": task_id,
        "idempotency_key": f"{task_id}:ag",
        "target": "antigravity",
        "task_type": "code_engineering",
        "state": "pending",
        "attempt": 0,
        "max_attempts": MAX_TOTAL_ATTEMPTS,
        "max_turns": DEFAULT_MAX_TURNS,
        "timeout_seconds": timeout,
        "payload": {
            "instruction": instruction,
            "worktree": worktree or "default"
        },
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    }

    url, key = get_supabase_client_config()
    if url or key:
        try:
            if not url or not key:
                raise ValueError("Incomplete remote configuration")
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
            with urllib.request.urlopen(req, timeout=5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                if not isinstance(data, list) or len(data) != 1 or not isinstance(data[0], dict) or data[0].get("task_id") != task_id:
                    raise ValueError("Ambiguous remote response")
                return {
                    "success": False,
                    "accepted": True,
                    "status": "queued",
                    "completed": False,
                    "verified": False,
                    "exit_code": None,
                    "output": f"Task {task_id} successfully enqueued into Supabase agent_tasks queue for Antigravity worker.",
                    "task_envelope": data[0],
                    "duration": 0.1
                }
        except Exception:
            return {"success": False, "accepted": None, "status": "uncertain", "completed": False,
                    "verified": False, "exit_code": None,
                    "error": "Remote queue outcome uncertain; reconcile before retrying.", "duration": 0.1}

    # Fallback to local queue file
    os.makedirs(LOCAL_DB_DIR, exist_ok=True)
    queue_file = os.path.join(LOCAL_DB_DIR, "antigravity_queue.jsonl")
    with open(queue_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(envelope) + "\n")

    return {
        "success": False,
        "accepted": True,
        "status": "queued",
        "completed": False,
        "verified": False,
        "exit_code": None,
        "output": f"Task {task_id} enqueued to local Antigravity queue ({queue_file}).",
        "task_envelope": envelope,
        "duration": 0.1
    }

def handoff_request(method: str, query: str, data: Optional[Dict[str, Any]] = None) -> Any:
    url, key = get_supabase_client_config()
    if not url or not key:
        raise RuntimeError("Durable handoff store is unavailable")
    req = urllib.request.Request(
        f"{url.rstrip('/')}/rest/v1/agent_handoffs{query}",
        data=json.dumps(data).encode() if data is not None else None,
        headers={"apikey": key, "Authorization": f"Bearer {key}",
                 "Content-Type": "application/json", "Prefer": "return=representation"},
        method=method,
    )
    with urllib.request.urlopen(req, timeout=5) as response:
        return json.loads(response.read().decode())


def structured_result(result: Dict[str, Any]) -> Dict[str, Any]:
    exit_code = result.get("exit_code")
    duration = result.get("duration")
    return {
        "success": result.get("success") is True,
        "exit_code": exit_code if type(exit_code) is int and -255 <= exit_code <= 255 else None,
        "duration": duration if type(duration) in (int, float) and 0 <= duration <= DEFAULT_TIMEOUT_SECONDS else None,
        "output": "READY" if result.get("output") == "READY" else None,
    }


def claim_assignment(task_id: str, source: str, target: str, kind: str, profile: str,
                     instruction: str, timeout: int, execution: str) -> tuple[Optional[dict], str]:
    claim_id = str(uuid.uuid5(uuid.NAMESPACE_URL, f"ziaflow-dispatch:{task_id}:{execution}"))
    digest = hashlib.sha256(json.dumps([source, target, kind, profile, instruction, timeout], ensure_ascii=False).encode()).hexdigest()
    payload = {"digest": digest, "execution": execution, "writeback": "pending"}
    record = {"id": claim_id, "task_id": task_id, "source_agent": source, "target_agent": target,
              "handoff_type": kind, "state": "running", "retry_count": 0,
              "max_retries": MAX_TOTAL_ATTEMPTS - 1, "timeout_seconds": timeout, "payload": payload}
    try:
        rows = handoff_request("POST", "", record)
        if len(rows) != 1 or rows[0].get("id") != claim_id:
            raise RuntimeError("Claim was not confirmed")
        return rows[0], "claimed"
    except urllib.error.HTTPError as exc:
        if exc.code != 409:
            raise
        exc.close()
    rows = handoff_request("GET", f"?id=eq.{claim_id}&select=*")
    if len(rows) != 1 or rows[0].get("payload", {}).get("digest") != digest:
        raise RuntimeError("Assignment identity conflicts with an existing claim")
    row = rows[0]
    if row["state"] == "failed" and row["retry_count"] < MAX_TOTAL_ATTEMPTS - 1:
        attempt = row["retry_count"]
        rows = handoff_request("PATCH", f"?id=eq.{claim_id}&state=eq.failed&retry_count=eq.{attempt}",
                               {"state": "running", "retry_count": attempt + 1})
        if rows:
            return rows[0], "claimed"
    return row, "existing"


def update_claim(claim: dict, state: str, payload: dict) -> dict:
    rows = handoff_request("PATCH", f"?id=eq.{claim['id']}&state=eq.{claim['state']}&retry_count=eq.{claim['retry_count']}",
                           {"state": state, "payload": payload})
    if len(rows) != 1:
        raise RuntimeError("Handoff update was not confirmed")
    return rows[0]


def linear_writeback(claim: dict, issue: str) -> dict:
    """Post once; ambiguous writes remain stopped until explicitly reconciled."""
    payload = dict(claim["payload"])
    if payload.get("writeback") not in ("pending", "retryable"):
        return claim
    orca = os.environ.get("ORCA_CLI_COMMAND") or ("orca" if IS_WINDOWS else "orca-ide")
    orca = shutil.which(orca) or orca
    if IS_WINDOWS and orca.lower().endswith((".cmd", ".bat")):
        return claim
    previous = payload["writeback"]
    payload["writeback"] = "sending"
    rows = handoff_request("PATCH", f"?id=eq.{claim['id']}&state=eq.completed&payload->>writeback=eq.{previous}",
                           {"payload": payload})
    if len(rows) != 1:
        return claim
    claim = rows[0]
    marker = f"[ziaflow-dispatch-result:{claim['id']}]"
    body = f"{marker}\nExecution completed.\n\n{payload.get('output') or ''}"
    args = [orca, "linear", "comment", "add", issue, "--body-file", "-", "--json"]
    if previous == "retryable":
        args.extend(["--write-id", payload["write_id"]])
    try:
        proc = subprocess.run(args, input=body, capture_output=True, text=True, timeout=30, shell=False)
        response = json.loads(proc.stdout)
        if proc.returncode == 0 and response.get("ok") is True:
            payload["writeback"] = "sent"
        elif previous == "pending" and response.get("error", {}).get("code") == "linear_write_unconfirmed" and response["error"].get("data", {}).get("writeId"):
            payload["writeback"] = "retryable"
            payload["write_id"] = response["error"]["data"]["writeId"]
        else:
            payload["writeback"] = "unconfirmed"
    except (OSError, subprocess.TimeoutExpired, ValueError, RuntimeError):
        # A timeout or unconfirmed write may already have posted; do not blindly retry.
        payload["writeback"] = "unconfirmed"
    return update_claim(claim, "completed", payload)


def dispatch(
    task_id: str,
    source_agent: str,
    target_agent: str,
    handoff_type: str,
    profile_or_target: str,
    instruction: str,
    timeout: int = DEFAULT_TIMEOUT_SECONDS,
    execution: str = "initial",
    linear_issue: Optional[str] = None,
    event_type: str = "assignment",
    authorized: bool = False,
) -> Dict[str, Any]:
    """Dispatch and audit a task; queue acceptance is not execution success.

    Antigravity queue acceptance returns status='queued' and completed=False.
    The CLI returns 2 for queue acceptance and 1 for dispatch failure.
    """
    _validate_timeout(timeout)
    if authorized is not True or event_type != "assignment" or "[ziaflow-dispatch-result:" in instruction:
        return {"success": False, "error": "Only authorized assignments can be dispatched"}
    if not task_id or not execution or (linear_issue and linear_issue != task_id):
        return {"success": False, "error": "Invalid assignment identity"}
    try:
        claim, disposition = claim_assignment(task_id, source_agent, target_agent, handoff_type,
                                              profile_or_target, instruction, timeout, execution)
    except Exception:
        return {"success": False, "error": "Durable execution claim could not be established"}
    if disposition != "claimed":
        if claim["state"] == "completed" and linear_issue:
            try:
                claim = linear_writeback(claim, linear_issue)
            except Exception:
                return {"success": False, "error": "Write-back state unavailable"}
        return {"success": claim["state"] == "completed", "status": claim["state"],
                "output": claim.get("payload", {}).get("output"),
                "writeback": claim.get("payload", {}).get("writeback")}
    print("[*] Dispatching authorized assignment")
    
    # 1. Record pending state

    log_dispatch("running", target_agent)

    # 2. Execute target runtime
    if target_agent == "hermes":
        result = run_hermes_task(profile=profile_or_target, prompt=instruction, timeout=timeout, job_id=claim["id"])
    elif target_agent == "orca":
        result = run_orca_task(command=instruction, worktree=profile_or_target, timeout=timeout)
    elif target_agent == "antigravity":
        result = run_antigravity_task(task_id=claim['id'], instruction=instruction, worktree=profile_or_target, timeout=timeout)
    else:
        result = {
            "success": False,
            "exit_code": 1,
            "error": f"Unsupported target agent '{target_agent}'"
        }

    # 3. Update audit log
    state = "queued" if result.get("status") == "queued" else ("completed" if result.get("success") else ("uncertain" if result.get("status") == "uncertain" or result.get("exit_code") == -1 else "failed"))
    payload = dict(claim["payload"])
    payload.update(structured_result(result))
    try:
        claim = update_claim(claim, state, payload)
        if state == "completed" and linear_issue:
            claim = linear_writeback(claim, linear_issue)
    except Exception:
        return {"success": False, "error": "Result persistence was not confirmed"}
    log_dispatch(state, target_agent)

    result["output"] = payload["output"]
    if result.get("error"):
        result["error"] = "Execution failed; see sanitized handoff evidence."
    result.pop("task_envelope", None)
    result["writeback"] = claim["payload"].get("writeback")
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
    parser.add_argument("--execution", default="initial", help="Explicitly authorized execution identifier")
    parser.add_argument("--linear-issue", help="Original Linear issue ID for result comment")
    parser.add_argument("--authorized", action="store_true", help="Assert this assignment was explicitly authorized")

    args = parser.parse_args()
    result = dispatch(
        task_id=args.task_id,
        source_agent=args.source,
        target_agent=args.target,
        handoff_type=args.type,
        profile_or_target=args.profile,
        instruction=args.prompt,
        timeout=args.timeout, execution=args.execution, linear_issue=args.linear_issue, authorized=args.authorized
    )

    print(json.dumps(result, indent=2))
    sys.exit(2 if result.get("status") == "queued" else (0 if result.get("success") else 1))

if __name__ == "__main__":
    try:
        main()
    finally:
        if sentry_sdk:
            try:
                sentry_sdk.flush(timeout=2)
            except Exception:
                pass

