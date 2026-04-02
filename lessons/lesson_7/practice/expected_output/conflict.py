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


def detect_conflicts(
    quality_review: str,
    security_review: str,
    test_review: str,
) -> list[dict]:
    """Detect conflicts between reviewer outputs.

    Checks for severity disagreements and overlapping concerns.
    """
    reviews = {}
    for name, raw in [("quality", quality_review), ("security", security_review), ("test", test_review)]:
        parsed = _safe_parse_review(raw)
        if parsed:
            reviews[name] = parsed

    conflicts = []

    # 1. Severity disagreement: compare verdicts
    verdicts = {name: r.get("verdict") for name, r in reviews.items() if r.get("verdict")}
    reviewer_names = list(verdicts.keys())
    for i in range(len(reviewer_names)):
        for j in range(i + 1, len(reviewer_names)):
            a, b = reviewer_names[i], reviewer_names[j]
            if verdicts[a] != verdicts[b]:
                if ("approve" in (verdicts[a], verdicts[b]) and
                        "request_changes" in (verdicts[a], verdicts[b])):
                    conflicts.append({
                        "type": "severity_disagreement",
                        "description": (
                            f"{a} reviewer says '{verdicts[a]}' but "
                            f"{b} reviewer says '{verdicts[b]}'"
                        ),
                        "reviewers": [a, b],
                    })

    # 2. Overlapping concerns: multiple reviewers flag same file
    file_to_reviewers: dict[str, list[str]] = {}
    for name, r in reviews.items():
        for issue in r.get("issues", []):
            if isinstance(issue, dict) and "file" in issue:
                file_to_reviewers.setdefault(issue["file"], []).append(name)
    for file, reviewers_list in file_to_reviewers.items():
        unique = list(dict.fromkeys(reviewers_list))
        if len(unique) > 1:
            conflicts.append({
                "type": "overlapping_concern",
                "description": f"Multiple reviewers flagged issues in {file}",
                "reviewers": unique,
            })

    return conflicts


def build_conflict_summary(conflicts: list[dict]) -> str:
    """Build a human-readable summary of detected conflicts."""
    if not conflicts:
        return "No conflicts detected."
    lines = []
    for conflict in conflicts:
        lines.append(f"- [{conflict['type']}] {conflict['description']}")
    return "\n".join(lines)
