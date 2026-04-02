"""Shared state definition for the code reviewer workflow.

The state flows through the LangGraph pipeline. Each node reads from
and writes to specific fields. No two nodes write to the same field.
"""

from typing import TypedDict


class ReviewState(TypedDict, total=False):
    """Shared state for the multi-agent code reviewer pipeline.

    Fields are grouped by which node writes them.
    total=False makes all fields optional so nodes only need to return
    the fields they write.
    """

    # Input fields (set before the graph runs)
    diff: str
    pr_metadata: dict

    # Summarizer output fields
    summary: str
    changed_files: list[str]
    has_source_changes: bool
    has_security_relevant_changes: bool

    # Reviewer output fields (each stores the raw JSON string from the LLM)
    quality_review: str
    security_review: str
    test_review: str

    # Aggregator output fields
    final_review: str
    overall_verdict: str
    action_items: list[str]
