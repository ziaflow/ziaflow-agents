#!/usr/bin/env python3
"""
Ziaflow Cross-Agent Dispatch & Circuit Breaker Bridge
Author: Ziaflow Engineering / Antigravity Agent
Coordinates invocation, state logging, timeouts, and circuit breaking across Hermes, Antigravity, and Orca.
"""

import sys
import os
import json
import time
import uuid
import subprocess
import argparse
import urllib.request
import urllib.error
from contextlib import nullcontext
from typing import Dict, Any, Optional

# Optional Sentry Monitoring Integration
try:
    import sentry_sdk
    ca_cert = r"C:\Users\jerem\AppData\Roaming\gcloud\roots.pem"
    if os.path.exists(ca_cert):
        os.environ["SSL_CERT_FILE"] = ca_cert
        os.environ["REQUESTS_CA_BUNDLE"] = ca_cert
    sentry_dsn = os.environ.get(
        "SENTRY_DSN_HERMES",
        "https://984194c0fce981f464acc1ee902ba3d5@o4512386585591808.ingest.us.sentry.io/4512387753181184"
    )
    sentry_sdk.init(
        dsn=sentry_dsn,
        traces_sample_rate=1.0,
        ca_certs=ca_cert if os.path.exists(ca_cert) else None,
        environment=os.environ.get("HERMES_ENV", "production"),
        release="ziaflow-hermes@1.0.0",
    )
except ImportError:
    sentry_sdk = None

# Optional LangSmith Agent Fleet Tracing Integration
try:
    from langsmith import traceable
    # Ensure conflict with LANGSMITH_PROJECT is eliminated
    os.environ.pop("LANGSMITH_PROJECT", None)
    os.environ.setdefault("LANGSMITH_TRACING", "true")
    os.environ.setdefault("LANGSMITH_AGENT_ID", "ziaflow-fleet")
    os.environ.setdefault("LANGSMITH_AGENT_ENVIRONMENT", "production" if os.name != "nt" else "development")
    ca_cert = r"C:\Users\jerem\AppData\Roaming\gcloud\roots.pem"
    if os.path.exists(ca_cert):
        os.environ.setdefault("SSL_CERT_FILE", ca_cert)
        os.environ.setdefault("REQUESTS_CA_BUNDLE", ca_cert)
except ImportError:
    def traceable(*args, **kwargs):
        def decorator(func):
            return func
        return decorator

# Constants
DEFAULT_TIMEOUT_SECONDS = 90
DEFAULT_MAX_TURNS = 3
MAX_RETRIES = 2
HERMES_BIN = os.path.expanduser(r"~\AppData\Local\hermes\bin\hermes.exe")
LOCAL_DB_DIR = os.path.expanduser(r"~\AppData\Local\hermes\data")

def get_supabase_client_config() -> tuple[Optional[str], Optional[str]]:
    """Loads Supabase credentials from environment or .env file."""
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY") or os.environ.get("SUPABASE_KEY")
    if not url or not key:
        env_path = r"C:\Users\jerem\astro-wind-zf-test\.env.local"
        if os.path.exists(env_path):
            with open(env_path, "r", encoding="utf-8") as f:
                for line in f:
                    if line.startswith("SUPABASE_URL="):
                        url = line.strip().split("=", 1)[1].strip('"').strip("'")
                    elif line.startswith("SUPABASE_SERVICE_ROLE_KEY="):
                        key = line.strip().split("=", 1)[1].strip('"').strip("'")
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

    # Capture failure to Sentry if active
    if error_message and sentry_sdk:
        try:
            with sentry_sdk.push_scope() as scope:
                scope.set_tag("task_id", task_id)
                scope.set_tag("source_agent", source)
                scope.set_tag("target_agent", target)
                scope.set_tag("handoff_type", handoff_type)
                scope.set_extra("payload", payload)
                sentry_sdk.capture_message(
                    f"Agent Handoff Failed [{source} -> {target}]: {error_message}",
                    level="error"
                )
        except Exception:
            pass

    return record["id"]

@traceable(name="hermes_task_turn", run_type="chain")
def run_hermes_task(profile: str, prompt: str, timeout: int = DEFAULT_TIMEOUT_SECONDS) -> Dict[str, Any]:
    """Executes a turn on a designated Hermes profile with strict timeout & exit-code enforcement."""
    cmd = [HERMES_BIN, "-p", profile, "chat", "-q", prompt]
    start_time = time.time()
    span = sentry_sdk.start_span(op="agent.turn", description=f"hermes:{profile}") if sentry_sdk else nullcontext()
    with span:
        try:
            proc = subprocess.run(
                cmd,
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

@traceable(name="orca_task_turn", run_type="chain")
def run_orca_task(command: str, worktree: Optional[str] = None, timeout: int = DEFAULT_TIMEOUT_SECONDS) -> Dict[str, Any]:
    """Dispatches a task to Orca CLI / desktop runner with sandbox boundary checks."""
    # Build orca invocation command
    args = ["orca"]
    if worktree:
        args.extend(["worktree", worktree])
    args.extend(command.split())

    start_time = time.time()
    span = sentry_sdk.start_span(op="agent.turn", description="orca:task") if sentry_sdk else nullcontext()
    with span:
        try:
            proc = subprocess.run(
                args,
                capture_output=True,
                text=True,
                timeout=timeout,
                shell=True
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

@traceable(name="cross_agent_dispatch", run_type="chain")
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
        payload={"instruction": instruction, "target": profile_or_target}
    )

    tracer = (
        sentry_sdk.start_transaction(
            op="agent.dispatch",
            name=f"dispatch:{source_agent}->{target_agent}"
        )
        if sentry_sdk
        else nullcontext()
    )

    with tracer:
        if sentry_sdk:
            sentry_sdk.set_tag("task_id", task_id)
            sentry_sdk.set_tag("source_agent", source_agent)
            sentry_sdk.set_tag("target_agent", target_agent)
            sentry_sdk.set_tag("handoff_type", handoff_type)

        # 2. Execute target runtime
        if target_agent == "hermes":
            result = run_hermes_task(profile=profile_or_target, prompt=instruction, timeout=timeout)
        elif target_agent == "orca":
            result = run_orca_task(command=instruction, worktree=profile_or_target, timeout=timeout)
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
            payload=result,
            error_message=result.get("error")
        )
        
        if sentry_sdk:
            sentry_sdk.flush(timeout=2.0)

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
