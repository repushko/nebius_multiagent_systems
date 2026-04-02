"""Evaluation framework for the multi-agent code reviewer.

Provides tools to measure review quality, compare approaches,
and track improvements across optimization iterations.
"""

from sample_diffs import SIMPLE_REFACTOR_DIFF, USER_DELETION_DIFF, DOCS_ONLY_DIFF


# TODO 1: Implement evaluate_review
# Takes:
#   review: dict — the review output (with issues lists)
#   expected_issues: list[dict] — expected issues, each with "file", "severity", "category"
# Returns dict with:
#   precision: float (0-1) — fraction of found issues that match expected (by file)
#   recall: float (0-1) — fraction of expected issues that were found (by file)
#   specificity_score: float (0-1) — average across issues: 1.0 if file+line present, 0.5 if only file, 0.0 if neither
#   actionability_score: float (0-1) — average across issues: 1.0 if suggestion present and > 20 chars, 0.5 if present but short, 0.0 if missing
def evaluate_review(review: dict, expected_issues: list[dict]) -> dict:
    pass


# TODO 2: Implement create_test_cases
# Returns a list of 3 test case dicts, each with:
#   name: str — descriptive name
#   diff: str — one of the sample diffs
#   expected_issues: list[dict] — expected findings with file, severity, category
#
# Test cases:
# 1. "simple_refactor" — SIMPLE_REFACTOR_DIFF
#    Expected: 0-1 quality issues (info level), no security issues
# 2. "user_deletion_endpoint" — USER_DELETION_DIFF
#    Expected: SQL injection (critical, security), missing auth check (warning, security),
#              missing tests (warning, test)
# 3. "docs_only" — DOCS_ONLY_DIFF
#    Expected: no issues or only info-level quality issues
def create_test_cases() -> list[dict]:
    pass


# TODO 3: Implement compare_approaches
# Takes:
#   single_result: dict — review from single-agent (has quality_issues, security_issues, test_gaps)
#   multi_result: dict — review from multi-agent pipeline (has final_review, overall_verdict)
# Returns dict with:
#   single_agent_issue_count: int
#   multi_agent_issue_count: int
#   single_agent_caught_critical_security: bool
#   multi_agent_caught_critical_security: bool
#   recommendation: str — which approach is better and why
def compare_approaches(single_result: dict, multi_result: dict) -> dict:
    pass
