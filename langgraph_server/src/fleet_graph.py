"""
LangGraph multi-agent fleet graph for Ziaflow Fleet.
Coordinates and routes across the 10 specialized agent profiles.
"""
import os
from typing import Dict, Any, List
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langgraph.graph import StateGraph, START, END

from src.state import FleetState
from src.agents import FLEET_PERSONAS, get_llm


def router_node(state: FleetState) -> Dict[str, Any]:
    """Analyzes task request and routes to the designated specialist."""
    messages = state.get("messages", [])
    last_user_msg = ""
    for m in reversed(messages):
        if isinstance(m, HumanMessage) or (hasattr(m, "type") and m.type == "human"):
            last_user_msg = str(m.content)
            break
        elif isinstance(m, dict) and m.get("role") == "user":
            last_user_msg = str(m.get("content", ""))
            break

    if not last_user_msg and messages:
        last_user_msg = str(messages[-1])

    text_lower = last_user_msg.lower()
    target = "coordinator"
    if any(k in text_lower for k in ["astro", "css", "tailwind", "component", "frontend", "supabase", "migration", "edge function"]):
        target = "web_engineer"
    elif any(k in text_lower for k in ["copy", "headline", "landing page", "messaging", "email copy"]):
        target = "copywriter"
    elif any(k in text_lower for k in ["seo", "serp", "sitemap", "keyword", "ranking", "search console", "schema.org"]):
        target = "seo_bot"
    elif any(k in text_lower for k in ["lead", "prospect", "sales", "crm", "close"]):
        target = "sales_leads"
    elif any(k in text_lower for k in ["invoice", "stripe", "billing", "payment", "bookkeeping"]):
        target = "finance_billing"
    elif any(k in text_lower for k in ["linear", "clickup", "sprint", "milestone", "ticket"]):
        target = "project_manager"
    elif any(k in text_lower for k in ["email", "inbox", "superhuman"]):
        target = "inbox_superhuman"
    elif any(k in text_lower for k in ["ga4", "clarity", "traffic", "anomaly", "analytics", "bounce"]):
        target = "analytics_monitor"
    elif any(k in text_lower for k in ["webhook", "sanitize", "inbound", "shield"]):
        target = "triage"
    elif any(k in text_lower for k in ["worktree", "refactor", "deep code", "test suite", "pr verification"]):
        target = "antigravity"

    return {
        "target_agent": target,
        "task_type": "fleet_dispatch",
        "status": "routed",
        "summary": f"Dispatched request to specialist: {target}"
    }


def make_specialist_node(agent_name: str):
    """Creates a LangGraph node handler for a specific fleet persona."""
    persona = FLEET_PERSONAS.get(agent_name, FLEET_PERSONAS["coordinator"])

    def specialist_handler(state: FleetState) -> Dict[str, Any]:
        messages = state.get("messages", [])
        last_user_msg = ""
        for m in reversed(messages):
            if isinstance(m, HumanMessage) or (hasattr(m, "type") and m.type == "human"):
                last_user_msg = str(m.content)
                break
            elif isinstance(m, dict) and m.get("role") == "user":
                last_user_msg = str(m.get("content", ""))
                break

        if not last_user_msg and messages:
            last_user_msg = str(messages[-1])

        llm = get_llm()
        executed_content = None
        status = "fallback"

        if llm:
            try:
                prompt = [
                    SystemMessage(content=persona["system_prompt"]),
                    HumanMessage(content=f"Task: {last_user_msg}\nProvide a role-specific response. Do not claim actions were executed or verified.")
                ]
                resp = llm.invoke(prompt)
                executed_content = resp.content
                status = "responded" if executed_content else "fallback"
            except TimeoutError:
                status = "timed_out"
            except Exception:
                status = "failed"

        if not executed_content:
            executed_content = (
                f"[{persona['role']}]\n"
                f"Request: '{last_user_msg}'\n"
                f"Scope: {persona['description']}\n"
                f"No task execution or verification occurred."
            )

        return {
            "messages": [AIMessage(content=executed_content)],
            "status": status,
            "summary": f"{agent_name}: {status}; task execution is not verified.",
            "evidence": {
                "agent": agent_name,
                "role": persona["role"],
                "verified": False
            }
        }

    return specialist_handler


def route_decision(state: FleetState) -> str:
    """Decides which specialist node to invoke based on state['target_agent']."""
    return state.get("target_agent", "coordinator")


builder = StateGraph(FleetState)

# Add Router node
builder.add_node("router", router_node)

# Add nodes for each specialist
for agent_id in FLEET_PERSONAS.keys():
    builder.add_node(agent_id, make_specialist_node(agent_id))

# Edges
builder.add_edge(START, "router")

# Conditional dispatch from router to specialists
builder.add_conditional_edges(
    "router",
    route_decision,
    {agent_id: agent_id for agent_id in FLEET_PERSONAS.keys()}
)

# All specialists conclude at END
for agent_id in FLEET_PERSONAS.keys():
    builder.add_edge(agent_id, END)

graph = builder.compile()
