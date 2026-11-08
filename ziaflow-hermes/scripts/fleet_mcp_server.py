#!/usr/bin/env python3
"""
ZiaFlow Agent Fleet MCP Server for Superhuman Go Integration
Exposes specialist agent capabilities to Superhuman Go via SSE / HTTP MCP.
"""

import os
import json
import subprocess
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP Server
mcp = FastMCP("ZiaflowFleet", host="127.0.0.1", port=8000)

HERMES_BIN = "/usr/local/bin/hermes"
HERMES_HOME = "/root/.hermes"

def _run_hermes(profile: str, query: str, timeout: int = 45) -> str:
    env = os.environ.copy()
    env["HERMES_HOME"] = HERMES_HOME
    cmd = [HERMES_BIN, "-p", profile, "chat", "-q", query]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=env)
        if res.returncode == 0 and res.stdout.strip():
            return res.stdout.strip()
        return res.stderr.strip() or "No output returned by specialist."
    except subprocess.TimeoutExpired:
        return f"Specialist '{profile}' timed out after {timeout}s (circuit breaker)."
    except Exception as e:
        return f"Execution error: {e}"

@mcp.tool()
def ask_specialist(profile: str, prompt: str) -> str:
    """Invokes a specialist profile on the Ziaflow fleet (e.g. 'triage', 'sales-leads', 'analytics-monitor', 'web-engineer', 'inbox-superhuman')."""
    return _run_hermes(profile, prompt)

@mcp.tool()
def get_fleet_status() -> str:
    """Returns the health, active profiles, and status of the 24/7 ZiaFlow cloud gateway."""
    state_file = os.path.join(HERMES_HOME, "gateway_state.json")
    if os.path.exists(state_file):
        try:
            with open(state_file, "r") as f:
                data = json.load(f)
            return f"Status: {data.get('gateway_state')}, PID: {data.get('pid')}, Served Profiles: {data.get('served_profiles')}"
        except Exception as e:
            return f"Error reading state: {e}"
    return "Gateway state file not found."

@mcp.tool()
def check_pipeline_stage(contact_or_email: str) -> str:
    """Queries Close CRM via sales-leads to check lead status, opportunity value, and activity history."""
    prompt = f"Check the Close CRM status and latest activity for {contact_or_email}. Summarize pipeline stage."
    return _run_hermes("sales-leads", prompt)

@mcp.tool()
def query_traffic_and_metrics() -> str:
    """Queries analytics-monitor to get a concise digest of current site traffic, conversions, and GSC status."""
    prompt = "Summarize the latest site traffic metrics, organic clicks, and conversion events."
    return _run_hermes("analytics-monitor", prompt)

if __name__ == "__main__":
    mcp.run(transport="sse")
