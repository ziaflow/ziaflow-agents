#!/usr/bin/env python3
"""
Ziaflow Agent Fleet Telemetry & LangSmith Tracer
Provides standardized LangSmith tracing for Antigravity agents, subagents, and CLI tools.
"""

import os
import sys
import json
import argparse
from typing import Any, Dict, Optional

# Load local environment configuration
_env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
if os.path.exists(_env_path):
    with open(_env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())

# Bound Windows Root CA if available
ca_cert = r"C:\Users\jerem\AppData\Roaming\gcloud\roots.pem"
if os.path.exists(ca_cert):
    os.environ.setdefault("SSL_CERT_FILE", ca_cert)
    os.environ.setdefault("REQUESTS_CA_BUNDLE", ca_cert)

# LangSmith Agent Fleet Defaults
os.environ.pop("LANGSMITH_PROJECT", None)
os.environ.setdefault("LANGSMITH_TRACING", "true")
os.environ.setdefault("LANGSMITH_ENDPOINT", "https://api.smith.langchain.com")
os.environ.setdefault("LANGSMITH_AGENT_ID", "ziaflow-fleet")
os.environ.setdefault("LANGSMITH_AGENT_ENVIRONMENT", "development" if os.name == "nt" else "production")

try:
    from langsmith import traceable, wrappers
except ImportError:
    def traceable(*args, **kwargs):
        def decorator(func):
            return func
        return decorator
    wrappers = None

@traceable(name="agent_tool_execution", run_type="tool")
def log_agent_tool(agent_name: str, tool_name: str, inputs: Dict[str, Any], outputs: Any) -> Dict[str, Any]:
    """Logs an agent tool execution step directly into LangSmith."""
    return {
        "agent": agent_name,
        "tool": tool_name,
        "inputs": inputs,
        "outputs": outputs,
        "status": "success"
    }

def main():
    parser = argparse.ArgumentParser(description="Ziaflow Agent Tool LangSmith Tracer")
    parser.add_argument("--agent", required=True, help="Agent identity (e.g. web-engineer, analytics-monitor, antigravity)")
    parser.add_argument("--tool", required=True, help="Name of tool or skill executed")
    parser.add_argument("--inputs", default="{}", help="JSON string or text input payload")
    parser.add_argument("--outputs", default="{}", help="JSON string or text output payload")
    args = parser.parse_args()

    try:
        in_payload = json.loads(args.inputs)
    except Exception:
        in_payload = {"raw_input": args.inputs}

    try:
        out_payload = json.loads(args.outputs)
    except Exception:
        out_payload = {"raw_output": args.outputs}

    result = log_agent_tool(args.agent, args.tool, in_payload, out_payload)
    print(f"[OK] Traced tool '{args.tool}' for agent '{args.agent}' to LangSmith fleet dashboard.")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
