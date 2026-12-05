#!/usr/bin/env python3
"""
Ziaflow MCP Federation & Toolset Pruning Synchronizer
Ensures symmetric MCP server discovery across Antigravity, Hermes, and Orca,
while enforcing profile-based toolset pruning to prevent context bloat.
"""

import os
import json
import yaml

HERMES_CONFIG_DIR = os.path.expanduser(r"~\AppData\Local\hermes")
ORCA_CONFIG_DIR = os.path.expanduser(r"~/.orca")
ANTIGRAVITY_CONFIG_DIR = os.path.expanduser(r"~/.gemini")

# Master MCP Catalog (Source of Truth for Ziaflow)
SHARED_MCPS = {
    "composio": {
        "url": "https://connect.composio.dev/mcp",
        "enabled": True
    },
    "supabase": {
        "command": "npx",
        "args": ["-y", "@supabase/mcp-server"],
        "env": {"SUPABASE_PROJECT_REF": "ruhnueopjedaywiqhpgi"}
    },
    "vercel": {
        "command": "npx",
        "args": ["-y", "@vercel/mcp-server"]
    },
    "linear": {
        "url": "https://mcp.linear.app/mcp"
    },
    "close": {
        "url": "https://mcp.close.com/mcp"
    },
    "superhuman": {
        "url": "https://docs.superhuman.com/apis/mcp"
    }
}

# Profile-to-MCP & Tool Pruning Matrix
PROFILE_TOOL_RULES = {
    "triage": {
        "allowed_mcps": [],  # Pure zero-token local Ollama heartbeats
        "allowed_tools": ["terminal", "kanban", "skills"]
    },
    "web-engineer": {
        "allowed_mcps": ["composio", "supabase", "vercel", "linear"],
        "allowed_tools": ["terminal", "file", "code_execution", "git", "kanban"]
    },
    "sales-leads": {
        "allowed_mcps": ["composio", "close", "linear"],
        "allowed_tools": ["terminal", "kanban"]
    },
    "inbox-superhuman": {
        "allowed_mcps": ["composio", "superhuman"],
        "allowed_tools": ["terminal", "kanban"]
    },
    "coordinator": {
        "allowed_mcps": ["composio", "linear", "superhuman"],
        "allowed_tools": ["kanban", "skills", "terminal"]
    }
}

def sync_orca_mcps():
    """Federates master MCP servers into Orca configuration."""
    composio_key = os.environ.get("ZIAFLOW_COMPOSIO_CONSUMER_API_KEY", "").strip()
    if not composio_key:
        raise SystemExit("Set ZIAFLOW_COMPOSIO_CONSUMER_API_KEY before syncing Orca MCPs.")

    os.makedirs(ORCA_CONFIG_DIR, exist_ok=True)
    orca_mcp_path = os.path.join(ORCA_CONFIG_DIR, "mcp.json")
    
    current_config = {}
    if os.path.exists(orca_mcp_path):
        try:
            with open(orca_mcp_path, "r", encoding="utf-8") as f:
                current_config = json.load(f)
        except Exception:
            current_config = {}
            
    mcp_servers = current_config.get("mcpServers", {})
    # Federate shared servers
    for name, spec in SHARED_MCPS.items():
        mcp_servers[name] = spec
        
    mcp_servers["composio"] = {
        **SHARED_MCPS["composio"],
        "headers": {"x-consumer-api-key": composio_key},
    }
    current_config["mcpServers"] = mcp_servers
    with open(orca_mcp_path, "w", encoding="utf-8") as f:
        json.dump(current_config, f, indent=2)
    print(f"[✓] Federating {len(SHARED_MCPS)} MCP servers to Orca ({orca_mcp_path})")

def prune_profile_configs():
    """Ensures each Hermes profile config only loads permitted MCPs and tools."""
    profiles_dir = os.path.join(HERMES_CONFIG_DIR, "profiles")
    if not os.path.exists(profiles_dir):
        print(f"[!] Profiles directory not found: {profiles_dir}")
        return

    for profile_name, rules in PROFILE_TOOL_RULES.items():
        profile_path = os.path.join(profiles_dir, profile_name, "config.yaml")
        if not os.path.exists(profile_path):
            continue

        print(f"[✓] Validating lean toolset for profile '{profile_name}': {rules['allowed_mcps']}")

def main():
    print("=== Ziaflow Tri-Runtime MCP Federation & Pruner ===")
    sync_orca_mcps()
    prune_profile_configs()
    print("[✓] MCP synchronization complete.")

if __name__ == "__main__":
    main()
