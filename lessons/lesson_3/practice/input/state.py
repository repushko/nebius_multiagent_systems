"""Shared state definition for the code reviewer workflow.

The state flows through the LangGraph pipeline. Each node reads from
and writes to specific fields. No two nodes write to the same field.
"""

from typing import TypedDict


# TODO: Define the ReviewState TypedDict
# This is the shared state that flows through the entire review pipeline.
#
# Input fields (set before the graph runs):
#   diff: str                              — the raw PR diff
#   pr_metadata: dict                      — PR title, author, description
#
# Summarizer output fields:
#   summary: str                           — structured summary of the PR
#   changed_files: list[str]               — list of changed file paths
#   has_source_changes: bool               — routing flag for source changes
#   has_security_relevant_changes: bool    — routing flag for security-relevant changes
#
# Reviewer output fields (each stores the raw JSON string from the LLM):
#   quality_review: str                    — quality reviewer's output
#   security_review: str                   — security reviewer's output
#   test_review: str                       — test reviewer's output
#
# Aggregator output fields:
#   final_review: str                      — the combined review document
#   overall_verdict: str                   — "approve", "request_changes", or "comment"
#   action_items: list[str]                — prioritized list of action items
