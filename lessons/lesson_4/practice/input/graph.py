"""LangGraph workflow definition for the multi-agent code reviewer.

This module defines the graph structure with conditional routing:
  START → summarize → [conditional: quality, security?, tests?] → aggregate → END

Routing is determined by the summarizer's analysis of the PR.
"""

from langgraph.graph import StateGraph, START, END
from state import ReviewState
from routing import route_reviewers


def summarize(state: ReviewState) -> dict:
    """Placeholder: summarize the PR diff."""
    return {}


def review_quality(state: ReviewState) -> dict:
    """Placeholder: review code quality."""
    return {}


def review_security(state: ReviewState) -> dict:
    """Placeholder: review security concerns."""
    return {}


def review_tests(state: ReviewState) -> dict:
    """Placeholder: review test coverage."""
    return {}


def aggregate(state: ReviewState) -> dict:
    """Placeholder: aggregate all reviews."""
    return {}


# Build the graph
builder = StateGraph(ReviewState)

# Add nodes
builder.add_node("summarize", summarize)
builder.add_node("review_quality", review_quality)
builder.add_node("review_security", review_security)
builder.add_node("review_tests", review_tests)
builder.add_node("aggregate", aggregate)

# Add edges
builder.add_edge(START, "summarize")

# TODO: Replace the three fixed edges below with conditional routing
# Use builder.add_conditional_edges("summarize", route_reviewers)
# The route_reviewers function returns a list of node names to activate
builder.add_edge("summarize", "review_quality")
builder.add_edge("summarize", "review_security")
builder.add_edge("summarize", "review_tests")

# All reviewers converge to aggregator
builder.add_edge("review_quality", "aggregate")
builder.add_edge("review_security", "aggregate")
builder.add_edge("review_tests", "aggregate")

builder.add_edge("aggregate", END)

# Compile
reviewer_graph = builder.compile()
