"""
LangGraph definition for the Ziaflow Coordinator Agent.
"""
import os
from typing import Dict, Any
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langgraph.graph import StateGraph, START, END

from src.state import FleetState
from src.agents import FLEET_PERSONAS, get_llm


def coordinator_node(state: FleetState) -> Dict[str, Any]:
    """Analyzes task request, classifies target agent, and produces coordinated plan."""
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

    # Simple deterministic classifier fallback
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

    llm = get_llm()
    system_text = (
        FLEET_PERSONAS["coordinator"]["system_prompt"]
        + "\nIdentify the assigned agent and summarize a proposed plan. Do not claim actions were executed or verified."
    )

    if llm:
        try:
            response = llm.invoke([
                SystemMessage(content=system_text),
                HumanMessage(content=f"Request: {last_user_msg}\nClassify and coordinate this task for the Ziaflow fleet.")
            ])
            ai_text = response.content
        except Exception:
            ai_text = (
                f"[Coordinator - Fallback Analysis]\n"
                f"Assigned Specialist: {target}\n"
                f"Task: {last_user_msg}\n"
                f"Status: Classification only; execution not verified."
            )
    else:
        ai_text = (
            f"[Coordinator Analysis]\n"
            f"Assigned Specialist: {target}\n"
            f"Role: {FLEET_PERSONAS.get(target, {}).get('role', 'Specialist')}\n"
            f"Plan: Classification only; no execution or staging was performed."
        )

    return {
        "messages": [AIMessage(content=ai_text)],
        "target_agent": target,
        "status": "classified",
        "summary": f"Task classified for {target}; execution not verified",
        "evidence": {
            "assigned_agent": target,
            "verified": False
        }
    }


builder = StateGraph(FleetState)
builder.add_node("coordinator", coordinator_node)
builder.add_edge(START, "coordinator")
builder.add_edge("coordinator", END)

graph = builder.compile()
