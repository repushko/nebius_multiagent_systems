"""Shared state definition for the code reviewer workflow."""

from typing import TypedDict


class ReviewState(TypedDict):
    """Shared state for the code reviewer pipeline."""

    # Input fields
    diff: str
    pr_metadata: dict

    # Summarizer output
    summary: str
    changed_files: list[str]
    has_source_changes: bool
    has_security_relevant_changes: bool

    # Reviewer outputs
    quality_review: str
    security_review: str
    test_review: str

    # Aggregator output
    final_review: str
    overall_verdict: str
    action_items: list[str]

    # TODO: Add a conflicts field (list[dict]) to store detected conflicts
