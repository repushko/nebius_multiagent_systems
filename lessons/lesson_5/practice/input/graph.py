"""LangGraph workflow definition for the multi-agent code reviewer."""

from langgraph.graph import StateGraph, START, END
from state import ReviewState
from routing import route_reviewers

# TODO: Import node functions from nodes.py and use them below
# Replace the placeholder functions with imports:
#   from nodes import (
#       summarize_node, quality_review_node,
#       security_review_node, test_review_node, aggregate_node,
#   )


def summarize(state: ReviewState) -> dict:
    """Placeholder — replace with summarize_node from nodes.py."""
    return {}


def review_quality(state: ReviewState) -> dict:
    """Placeholder — replace with quality_review_node from nodes.py."""
    return {}


def review_security(state: ReviewState) -> dict:
    """Placeholder — replace with security_review_node from nodes.py."""
    return {}


def review_tests(state: ReviewState) -> dict:
    """Placeholder — replace with test_review_node from nodes.py."""
    return {}


def aggregate(state: ReviewState) -> dict:
    """Placeholder — replace with aggregate_node from nodes.py."""
    return {}


# Build the graph
builder = StateGraph(ReviewState)

builder.add_node("summarize", summarize)
builder.add_node("review_quality", review_quality)
builder.add_node("review_security", review_security)
builder.add_node("review_tests", review_tests)
builder.add_node("aggregate", aggregate)

builder.add_edge(START, "summarize")
builder.add_conditional_edges("summarize", route_reviewers)
builder.add_edge("review_quality", "aggregate")
builder.add_edge("review_security", "aggregate")
builder.add_edge("review_tests", "aggregate")
builder.add_edge("aggregate", END)

reviewer_graph = builder.compile()
