"""LangGraph workflow definition for the multi-agent code reviewer."""

from langgraph.graph import StateGraph, START, END
from state import ReviewState
from routing import route_reviewers
from nodes import (
    summarize_node,
    quality_review_node,
    security_review_node,
    test_review_node,
    aggregate_node,
)

# Build the graph
builder = StateGraph(ReviewState)

builder.add_node("summarize", summarize_node)
builder.add_node("review_quality", quality_review_node)
builder.add_node("review_security", security_review_node)
builder.add_node("review_tests", test_review_node)
builder.add_node("aggregate", aggregate_node)

builder.add_edge(START, "summarize")
builder.add_conditional_edges("summarize", route_reviewers)
builder.add_edge("review_quality", "aggregate")
builder.add_edge("review_security", "aggregate")
builder.add_edge("review_tests", "aggregate")
builder.add_edge("aggregate", END)

reviewer_graph = builder.compile()
