"""
Composio MCP Tool Bridge
Allows atomic agents, Python micro-agents, and command-line scripts to interact
with Composio tools and integrations (Gmail, Calendar, Slack, GitHub, Close, etc.)
"""

import os
import sys
import json
import requests

COMPOSIO_API_KEY = os.environ.get("COMPOSIO_API_KEY", "ck_nzeAvXdKJ984QWoDfkZf")
COMPOSIO_MCP_URL = "https://connect.composio.dev/mcp"

def get_headers():
    return {
        "x-consumer-api-key": COMPOSIO_API_KEY,
        "Content-Type": "application/json"
    }

def list_composio_tools():
    """Query available tools from Composio MCP."""
    try:
        payload = {
            "jsonrpc": "2.0",
            "method": "tools/list",
            "id": 1,
            "params": {}
        }
        res = requests.post(COMPOSIO_MCP_URL, json=payload, headers=get_headers(), timeout=15)
        if res.status_code == 200:
            return res.json().get("result", {}).get("tools", [])
        return {"error": f"Status {res.status_code}: {res.text}"}
    except Exception as e:
        return {"error": str(e)}

def execute_composio_tool(tool_name: str, arguments: dict):
    """Execute a specific Composio tool via MCP call."""
    try:
        payload = {
            "jsonrpc": "2.0",
            "method": "tools/call",
            "id": 2,
            "params": {
                "name": tool_name,
                "arguments": arguments
            }
        }
        res = requests.post(COMPOSIO_MCP_URL, json=payload, headers=get_headers(), timeout=30)
        if res.status_code == 200:
            return res.json().get("result", {})
        return {"error": f"Status {res.status_code}: {res.text}"}
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "list":
        tools = list_composio_tools()
        print(json.dumps(tools, indent=2))
    elif len(sys.argv) > 2 and sys.argv[1] == "call":
        tool_name = sys.argv[2]
        args = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
        result = execute_composio_tool(tool_name, args)
        print(json.dumps(result, indent=2))
    else:
        print("Usage: python composio_mcp_bridge.py [list | call <tool_name> '<args_json>']")

