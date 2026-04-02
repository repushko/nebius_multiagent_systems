"""Routing logic for the code reviewer workflow.

Determines which reviewers should run based on the PR characteristics
identified by the summarizer. This implements conditional execution
to save tokens and reduce latency on PRs that don't need all reviewers.
"""

from state import ReviewState


# TODO: Implement the route_reviewers function
# Takes state: ReviewState, returns list[str] of node names to activate.
#
# Rules:
# - "review_quality" ALWAYS runs (every PR needs quality review)
# - "review_security" runs ONLY if state["has_security_relevant_changes"] is True
# - "review_tests" runs ONLY if state["has_source_changes"] is True
#
# Example returns:
#   - Docs-only PR: ["review_quality"]
#   - Normal source PR: ["review_quality", "review_tests"]
#   - PR touching auth code: ["review_quality", "review_security", "review_tests"]
