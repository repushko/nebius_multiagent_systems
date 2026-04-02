"""Conflict detection and resolution for the code reviewer."""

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


def detect_conflicts(
    quality_review: str,
    security_review: str,
    test_review: str,
) -> list[dict]:
    """Detect conflicts between reviewer outputs.

    Returns a list of conflict dicts with type, description, and involved reviewers.
    """
    conflicts = []

    reviews = {
        "quality": _safe_parse_review(quality_review),
        "security": _safe_parse_review(security_review),
        "test": _safe_parse_review(test_review),
    }
    # Filter to only parsed reviews
    parsed = {k: v for k, v in reviews.items() if v is not None}

    if len(parsed) < 2:
        return conflicts

    # Check for severity disagreements
    verdicts = {name: review.get("verdict", "comment") for name, review in parsed.items()}
    reviewer_names = list(verdicts.keys())
    for i in range(len(reviewer_names)):
        for j in range(i + 1, len(reviewer_names)):
            name_a, name_b = reviewer_names[i], reviewer_names[j]
            verdict_a, verdict_b = verdicts[name_a], verdicts[name_b]
            if (verdict_a == "approve" and verdict_b == "request_changes") or \
               (verdict_a == "request_changes" and verdict_b == "approve"):
                conflicts.append({
                    "type": "severity_disagreement",
                    "description": (
                        f"{name_a} reviewer says '{verdict_a}' but "
                        f"{name_b} reviewer says '{verdict_b}'"
                    ),
                    "reviewers": [name_a, name_b],
                })

    # Check for overlapping file concerns
    files_by_reviewer: dict[str, set[str]] = {}
    for name, review in parsed.items():
        files = set()
        for issue in review.get("issues", []):
            if isinstance(issue, dict) and "file" in issue:
                files.add(issue["file"])
        if files:
            files_by_reviewer[name] = files

    reviewer_names = list(files_by_reviewer.keys())
    for i in range(len(reviewer_names)):
        for j in range(i + 1, len(reviewer_names)):
            name_a, name_b = reviewer_names[i], reviewer_names[j]
            overlap = files_by_reviewer[name_a] & files_by_reviewer[name_b]
            if overlap:
                conflicts.append({
                    "type": "overlapping_concern",
                    "description": (
                        f"{name_a} and {name_b} reviewers both flag issues in: "
                        f"{', '.join(sorted(overlap))}"
                    ),
                    "reviewers": [name_a, name_b],
                })

    return conflicts


def build_conflict_summary(conflicts: list[dict]) -> str:
    """Build a human-readable summary of detected conflicts."""
    if not conflicts:
        return "No conflicts detected."

    lines = ["Detected conflicts between reviewers:"]
    for i, conflict in enumerate(conflicts, 1):
        lines.append(
            f"  {i}. [{conflict['type']}] {conflict['description']}"
        )
    return "\n".join(lines)
