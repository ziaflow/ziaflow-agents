#!/usr/bin/env python3
"""
ZiaFlow Agent Fleet MCP Server
Bridges Antigravity, Superhuman, and Ziaflow CLI tools to the Hermes Multi-Agent Fleet.
Cross-platform: runs locally on Windows and remotely on Cloud Hermes Gateway (Linux).
"""

import os
import sys
import json
import shutil
import platform
import subprocess
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP Server
mcp = FastMCP("ZiaflowFleet", host="127.0.0.1", port=8000)

IS_WINDOWS = platform.system() == "Windows"

DEFAULT_HERMES_BIN = (
    r"C:\Users\jerem\AppData\Local\hermes\bin\hermes.cmd"
    if IS_WINDOWS
    else "/usr/local/bin/hermes"
)

DEFAULT_HERMES_HOME = (
    os.path.expanduser(r"~\AppData\Local\hermes")
    if IS_WINDOWS
    else "/root/.hermes"
)

HERMES_BIN = os.environ.get("HERMES_BIN", shutil.which("hermes") or DEFAULT_HERMES_BIN)
HERMES_HOME = os.environ.get("HERMES_HOME", DEFAULT_HERMES_HOME)

def _run_hermes(profile: str, query: str, timeout: int = 60) -> str:
    env = os.environ.copy()
    env["HERMES_HOME"] = HERMES_HOME
    
    cmd = [HERMES_BIN, "-p", profile, "chat", "-q", query]
    try:
        # Use shell=True on Windows for .cmd wrappers
        use_shell = IS_WINDOWS and HERMES_BIN.lower().endswith(".cmd")
        res = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            env=env,
            shell=use_shell
        )
        output = res.stdout.strip()
        if res.returncode == 0 and output:
            return output
        err = res.stderr.strip()
        return err or output or f"No output returned by specialist '{profile}'."
    except subprocess.TimeoutExpired:
        return f"Specialist '{profile}' timed out after {timeout}s (circuit breaker triggered)."
    except Exception as e:
        return f"Execution error invoking '{profile}': {e}"

@mcp.tool()
def ask_specialist(profile: str, prompt: str) -> str:
    """Invokes a specialist profile on the Ziaflow fleet:
    - 'coordinator': Lead agent for task orchestration and priorities
    - 'web-engineer': AstroWind, Vercel, Supabase, Sanity web engineering
    - 'copywriter': High-converting web copy, landing pages, value props, CRO
    - 'finance-billing': Invoicing, Square and QuickBooks bookkeeping
    - 'project-manager': Linear and GitHub sprint and issue tracking
    - 'seo-bot': Ziaflow SEO audit, keyword rankings, technical optimization
    - 'sales-leads': Close CRM, Customer.io, lead intake, pipeline review
    - 'inbox-superhuman': Executive email triage, correspondence, drafts
    - 'analytics-monitor': Site traffic, GA4, Clarity, GSC monitoring
    - 'triage': Fast zero-cost initial request assessment
    """
    return _run_hermes(profile, prompt)

@mcp.tool()
def dispatch_coordinator_task(task_description: str) -> str:
    """Dispatches a high-level task to the Ziaflow Lead Agent ('coordinator') to evaluate dependencies, assign specialist agents, and propose an execution plan."""
    prompt = f"Please coordinate and plan the following task for ZiaFlow. Identify requirements, which specialist agents should handle each component, and acceptance criteria:\n\n{task_description}"
    return _run_hermes("coordinator", prompt, timeout=90)

@mcp.tool()
def get_fleet_status() -> str:
    """Returns the health, active profiles, and status of the ZiaFlow agent fleet gateway."""
    state_file = os.path.join(HERMES_HOME, "gateway_state.json")
    if os.path.exists(state_file):
        try:
            with open(state_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            return (
                f"Gateway State: {data.get('gateway_state')}\n"
                f"PID: {data.get('pid')}\n"
                f"Active Agents: {data.get('active_agents')}\n"
                f"Served Profiles ({len(data.get('served_profiles', []))}): {', '.join(data.get('served_profiles', []))}"
            )
        except Exception as e:
            return f"Error reading state file: {e}"
    return f"Gateway state file not found at {state_file}."

@mcp.tool()
def check_pipeline_stage(contact_or_email: str) -> str:
    """Queries Close CRM via sales-leads to check lead status, opportunity value, and activity history."""
    prompt = f"Check the Close CRM status and latest activity for '{contact_or_email}'. Summarize pipeline stage, deal value, and recommended next action."
    return _run_hermes("sales-leads", prompt)

@mcp.tool()
def query_traffic_and_metrics() -> str:
    """Queries analytics-monitor to get a concise digest of current site traffic, conversions, and GSC status."""
    prompt = "Summarize the latest site traffic metrics, organic clicks, and conversion events for ziaflow.com."
    return _run_hermes("analytics-monitor", prompt)

@mcp.tool()
def list_fleet_profiles() -> str:
    """Lists all available Ziaflow specialist agent profiles, their primary roles, and supported operations."""
    profiles = {
        "coordinator": "Lead Agent & Orchestrator. Directs workflow, manages sprint backlogs, delegates to specialists.",
        "web-engineer": "Web Developer. Builds and maintains Ziaflow website (Astro, Vercel, Supabase, Sanity).",
        "copywriter": "Copywriter. Crafts persuasive landing page copy, value propositions, and CRO optimization.",
        "finance-billing": "Finance Specialist. Manages QuickBooks invoicing and Square payments with human approval.",
        "project-manager": "Project Manager. Organizes Linear sprints, GitHub issues, and milestone tracking.",
        "seo-bot": "SEO Specialist. Monitors GSC rankings, keyword opportunities, and technical SEO health.",
        "sales-leads": "Sales & CRM Lead. Manages Close CRM pipelines, Customer.io flows, and B2B outreach.",
        "inbox-superhuman": "Executive Assistant. Triages Superhuman emails, categorizes inquiries, and prepares drafts.",
        "analytics-monitor": "Growth Monitor. Tracks GA4 traffic, Microsoft Clarity heatmaps, and Core Web Vitals.",
        "triage": "Fast Guardrail. Zero-cost fast triage for raw incoming webhooks and requests."
    }
    lines = ["ZiaFlow Agent Fleet Profiles:"]
    for name, desc in profiles.items():
        lines.append(f"• {name}: {desc}")
    return "\n".join(lines)

if __name__ == "__main__":
    transport = "stdio" if "--stdio" in sys.argv else "sse"
    mcp.run(transport=transport)
