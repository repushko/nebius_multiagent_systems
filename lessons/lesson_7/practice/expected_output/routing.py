"""Routing logic for the code reviewer workflow."""

from state import ReviewState


def route_reviewers(state: ReviewState) -> list[str]:
    """Determine which reviewers should run based on PR characteristics.

    Args:
        state: Current workflow state with summarizer flags set.

    Returns:
        List of reviewer node names to activate.
    """
    reviewers = ["review_quality"]  # Always runs

    if state.get("has_security_relevant_changes", False):
        reviewers.append("review_security")

    if state.get("has_source_changes", False):
        reviewers.append("review_tests")

    return reviewers
