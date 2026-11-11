"""
State definitions for the Ziaflow Agent Fleet.
"""
from typing import Annotated, Any, Dict, List, Optional
from typing_extensions import TypedDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class FleetState(TypedDict):
    """Unified state schema for Ziaflow Fleet multi-agent graph."""
    messages: Annotated[List[BaseMessage], add_messages]
    target_agent: Optional[str]
    task_type: Optional[str]
    status: Optional[str]
    summary: Optional[str]
    evidence: Optional[Dict[str, Any]]
