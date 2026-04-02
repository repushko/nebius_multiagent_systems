"""Evaluation framework for the multi-agent code reviewer."""

from sample_diffs import SIMPLE_REFACTOR_DIFF, USER_DELETION_DIFF, DOCS_ONLY_DIFF


def evaluate_review(review: dict, expected_issues: list[dict]) -> dict:
    """Evaluate a review against expected issues.

    Returns precision, recall, specificity, and actionability scores.
    """
    # Collect all reported issues across categories
    found_issues = []
    for key in ["quality_issues", "security_issues", "test_gaps", "test_issues"]:
        found_issues.extend(review.get(key, []))

    if not found_issues and not expected_issues:
        return {
            "precision": 1.0,
            "recall": 1.0,
            "specificity_score": 1.0,
            "actionability_score": 1.0,
        }

    # Precision: fraction of found issues that match expected (by file)
    expected_files = {issue["file"] for issue in expected_issues}
    if found_issues:
        matching = sum(
            1 for issue in found_issues
            if isinstance(issue, dict) and issue.get("file") in expected_files
        )
        precision = matching / len(found_issues) if found_issues else 0.0
    else:
        precision = 1.0 if not expected_issues else 0.0

    # Recall: fraction of expected issues found (by file)
    found_files = {
        issue["file"] for issue in found_issues
        if isinstance(issue, dict) and "file" in issue
    }
    if expected_issues:
        recalled = sum(1 for issue in expected_issues if issue["file"] in found_files)
        recall = recalled / len(expected_issues)
    else:
        recall = 1.0

    # Specificity: do issues reference specific files and lines?
    specificity_scores = []
    for issue in found_issues:
        if not isinstance(issue, dict):
            specificity_scores.append(0.0)
            continue
        if issue.get("file") and issue.get("line"):
            specificity_scores.append(1.0)
        elif issue.get("file"):
            specificity_scores.append(0.5)
        else:
            specificity_scores.append(0.0)
    specificity_score = (
        sum(specificity_scores) / len(specificity_scores) if specificity_scores else 0.0
    )

    # Actionability: do issues have concrete suggestions?
    actionability_scores = []
    for issue in found_issues:
        if not isinstance(issue, dict):
            actionability_scores.append(0.0)
            continue
        suggestion = issue.get("suggestion", "")
        if suggestion and len(suggestion) > 20:
            actionability_scores.append(1.0)
        elif suggestion:
            actionability_scores.append(0.5)
        else:
            actionability_scores.append(0.0)
    actionability_score = (
        sum(actionability_scores) / len(actionability_scores)
        if actionability_scores
        else 0.0
    )

    return {
        "precision": precision,
        "recall": recall,
        "specificity_score": specificity_score,
        "actionability_score": actionability_score,
    }


def create_test_cases() -> list[dict]:
    """Create reference test cases for evaluation."""
    return [
        {
            "name": "simple_refactor",
            "diff": SIMPLE_REFACTOR_DIFF,
            "expected_issues": [
                {"file": "utils/helpers.py", "severity": "info", "category": "quality"},
            ],
        },
        {
            "name": "user_deletion_endpoint",
            "diff": USER_DELETION_DIFF,
            "expected_issues": [
                {"file": "api/routes/users.py", "severity": "critical", "category": "security"},
                {"file": "api/routes/users.py", "severity": "warning", "category": "security"},
                {"file": "api/routes/users.py", "severity": "warning", "category": "test"},
            ],
        },
        {
            "name": "docs_only",
            "diff": DOCS_ONLY_DIFF,
            "expected_issues": [],
        },
    ]


def compare_approaches(single_result: dict, multi_result: dict) -> dict:
    """Compare single-agent vs multi-agent review results."""
    # Count issues from single agent
    single_issues = []
    for key in ["quality_issues", "security_issues", "test_gaps"]:
        single_issues.extend(single_result.get(key, []))

    # Count issues from multi-agent (parse final_review if needed)
    multi_issues = []
    for key in ["quality_issues", "security_issues", "test_issues"]:
        multi_issues.extend(multi_result.get(key, []))

    # Check for critical security findings
    single_critical = any(
        isinstance(i, dict) and i.get("severity") == "critical"
        for i in single_result.get("security_issues", [])
    )
    multi_critical = any(
        isinstance(i, dict) and i.get("severity") == "critical"
        for i in multi_result.get("security_issues", [])
    )

    # Generate recommendation
    if multi_critical and not single_critical:
        recommendation = (
            "Multi-agent approach is recommended: it caught critical security "
            "issues that the single agent missed."
        )
    elif len(multi_issues) > len(single_issues):
        recommendation = (
            "Multi-agent approach provides more thorough coverage with "
            f"{len(multi_issues)} issues found vs {len(single_issues)}."
        )
    elif len(single_issues) >= len(multi_issues):
        recommendation = (
            "Single-agent approach may be sufficient for this type of PR. "
            "Consider cost-benefit trade-off."
        )
    else:
        recommendation = "Both approaches perform similarly."

    return {
        "single_agent_issue_count": len(single_issues),
        "multi_agent_issue_count": len(multi_issues),
        "single_agent_caught_critical_security": single_critical,
        "multi_agent_caught_critical_security": multi_critical,
        "recommendation": recommendation,
    }
