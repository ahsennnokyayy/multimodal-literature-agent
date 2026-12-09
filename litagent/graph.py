"""LangGraph orkestrasyonu.

search -> document -> synthesize --(strateji != reflection)--> finalize
                           ^   |
                           |   +--(reflection)--> critic --(onaylanmadı ve tur < MAX)--+
                           +-------------------------------------------------------------+
"""
from operator import or_
from typing import Annotated, Any, TypedDict

from langgraph.graph import END, StateGraph

from litagent.agents.critic_agent import critic_node, finalize_node, synthesize_node
from litagent.agents.search_agent import search_node
from litagent.agents.vision_agent import document_node
from litagent.config import MAX_REVISIONS


class State(TypedDict, total=False):
    topic: str
    strategy: str          # basic | role | cot | reflection
    max_papers: int
    papers: list[Any]
    visuals: list[Any]
    extractions: list[Any]
    draft: str
    critique: Any
    revisions: int
    report: str
    timings: Annotated[dict, or_]   # her düğüm kendi süresini ekler


def after_synthesize(state: State) -> str:
    return "critic" if state["strategy"] == "reflection" else "finalize"


def after_critic(state: State) -> str:
    if state["critique"].approved or state["revisions"] >= MAX_REVISIONS:
        return "finalize"
    return "synthesize"


def build_graph():
    g = StateGraph(State)
    g.add_node("search", search_node)
    g.add_node("document", document_node)
    g.add_node("synthesize", synthesize_node)
    g.add_node("critic", critic_node)
    g.add_node("finalize", finalize_node)

    g.set_entry_point("search")
    g.add_edge("search", "document")
    g.add_edge("document", "synthesize")
    g.add_conditional_edges("synthesize", after_synthesize, {"critic": "critic", "finalize": "finalize"})
    g.add_conditional_edges("critic", after_critic, {"synthesize": "synthesize", "finalize": "finalize"})
    g.add_edge("finalize", END)
    return g.compile()
