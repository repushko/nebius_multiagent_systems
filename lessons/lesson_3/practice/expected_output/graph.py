"""LangGraph workflow definition for the multi-agent code reviewer."""

from langgraph.graph import StateGraph, START, END
from state import ReviewState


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

# Add edges — summarizer fans out to three parallel reviewers
builder.add_edge(START, "summarize")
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
