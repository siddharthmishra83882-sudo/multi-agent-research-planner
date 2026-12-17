from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from nodes import (
    ResearchState,
    experiment_designer_node,
    gap_finder_node,
    human_review_node,
    searcher_node,
)


def route_after_review(state: ResearchState) -> str:
    feedback = (state.get("human_feedback") or "").strip().lower()
    if not feedback or feedback == "approve":
        return END
    return "experiment_designer"


builder = StateGraph(ResearchState)

builder.add_node("searcher", searcher_node)
builder.add_node("gap_finder", gap_finder_node)
builder.add_node("experiment_designer", experiment_designer_node)
builder.add_node("human_review", human_review_node)

builder.add_edge(START, "searcher")
builder.add_edge("searcher", "gap_finder")
builder.add_edge("gap_finder", "experiment_designer")
builder.add_edge("experiment_designer", "human_review")
builder.add_conditional_edges("human_review", route_after_review)

checkpointer = MemorySaver()
research_graph = builder.compile(
    checkpointer=checkpointer,
    interrupt_before=["human_review"],
)