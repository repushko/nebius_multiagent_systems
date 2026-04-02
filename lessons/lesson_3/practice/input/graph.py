"""LangGraph workflow definition for the multi-agent code reviewer.

This module defines the graph structure:
  START → summarize → [review_quality, review_security, review_tests] → aggregate → END

The three reviewers run in parallel after the summarizer completes.
"""

from langgraph.graph import StateGraph, START, END
from state import ReviewState


# TODO 1: Define placeholder node functions
# Each function takes `state: ReviewState` and returns a dict.
# For now, return an empty dict — we'll implement them in Practice 5.
#
# Define these functions:
#   - summarize(state: ReviewState) -> dict
#   - review_quality(state: ReviewState) -> dict
#   - review_security(state: ReviewState) -> dict
#   - review_tests(state: ReviewState) -> dict
#   - aggregate(state: ReviewState) -> dict


# TODO 2: Build the graph
# - Create a StateGraph with ReviewState
# - Add each function as a node (use the function name as the node name)
# - Add edges:
#     START → "summarize"
#     "summarize" → "review_quality"
#     "summarize" → "review_security"
#     "summarize" → "review_tests"
#     "review_quality" → "aggregate"
#     "review_security" → "aggregate"
#     "review_tests" → "aggregate"
#     "aggregate" → END
# - Compile the graph and assign to `reviewer_graph`
