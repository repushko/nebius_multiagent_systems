"""Conflict detection and resolution for the code reviewer.

When multiple reviewers analyze the same PR, they may disagree.
This module detects those disagreements and surfaces them so the
aggregator can address them explicitly rather than hiding them.
"""

import json


def _safe_parse_review(review_json: str) -> dict | None:
    """Safely parse a review JSON string, returning None on failure."""
    if not review_json:
        return None
    try:
        if "```json" in review_json:
            review_json = review_json.split("```json")[1].split("```")[0]
        elif "```" in review_json:
            review_json = review_json.split("```")[1].split("```")[0]
        return json.loads(review_json.strip())
    except (json.JSONDecodeError, IndexError):
        return None


# TODO 1: Implement detect_conflicts
# Takes three review JSON strings (any can be None or empty).
# Returns a list of conflict dicts.
#
# Detection rules:
# 1. Severity disagreement: compare verdicts across reviewers.
#    If one says "approve" and another says "request_changes", that's a conflict.
#    Conflict dict: {"type": "severity_disagreement", "description": "...", "reviewers": ["quality", "security"]}
#
# 2. Overlapping concerns: check if multiple reviewers flag issues in the same file.
#    Conflict dict: {"type": "overlapping_concern", "description": "...", "reviewers": ["quality", "security"]}
#
# Use _safe_parse_review to parse each review. Skip reviews that fail to parse.
def detect_conflicts(
    quality_review: str,
    security_review: str,
    test_review: str,
) -> list[dict]:
    pass


# TODO 2: Implement build_conflict_summary
# Takes a list of conflict dicts and returns a human-readable string.
# If no conflicts, return "No conflicts detected."
# Otherwise, format each conflict on its own line with type and description.
def build_conflict_summary(conflicts: list[dict]) -> str:
    pass
