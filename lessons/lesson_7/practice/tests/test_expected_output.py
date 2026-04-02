"""Tests for Practice 7: Evaluation and optimization."""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "expected_output"))


class TestEvaluation:
    """Test the evaluation framework."""

    def test_evaluate_review_exists(self):
        from evaluation import evaluate_review
        assert callable(evaluate_review)

    def test_evaluate_review_perfect_score(self):
        from evaluation import evaluate_review
        review = {
            "security_issues": [
                {"file": "users.py", "line": "25", "severity": "critical",
                 "description": "SQL injection vulnerability",
                 "suggestion": "Use parameterized queries instead of string formatting"}
            ]
        }
        expected = [{"file": "users.py", "severity": "critical", "category": "security"}]
        scores = evaluate_review(review, expected)
        assert scores["precision"] == 1.0
        assert scores["recall"] == 1.0
        assert scores["specificity_score"] == 1.0
        assert scores["actionability_score"] == 1.0

    def test_evaluate_review_no_issues(self):
        from evaluation import evaluate_review
        scores = evaluate_review({}, [])
        assert scores["precision"] == 1.0
        assert scores["recall"] == 1.0

    def test_evaluate_review_missed_issues(self):
        from evaluation import evaluate_review
        review = {"security_issues": []}
        expected = [{"file": "users.py", "severity": "critical", "category": "security"}]
        scores = evaluate_review(review, expected)
        assert scores["recall"] == 0.0

    def test_create_test_cases_returns_three(self):
        from evaluation import create_test_cases
        cases = create_test_cases()
        assert len(cases) == 3
        for case in cases:
            assert "name" in case
            assert "diff" in case
            assert "expected_issues" in case
            assert isinstance(case["diff"], str)
            assert len(case["diff"]) > 0

    def test_create_test_cases_has_security_case(self):
        from evaluation import create_test_cases
        cases = create_test_cases()
        security_case = next(
            (c for c in cases if any(
                i.get("category") == "security" for i in c["expected_issues"]
            )),
            None,
        )
        assert security_case is not None, "Must have a test case with expected security issues"

    def test_compare_approaches_exists(self):
        from evaluation import compare_approaches
        assert callable(compare_approaches)

    def test_compare_approaches_output(self):
        from evaluation import compare_approaches
        single = {"quality_issues": [{"file": "a.py"}], "security_issues": [], "test_gaps": []}
        multi = {
            "quality_issues": [{"file": "a.py"}],
            "security_issues": [{"file": "b.py", "severity": "critical"}],
            "test_issues": [],
        }
        result = compare_approaches(single, multi)
        assert "single_agent_issue_count" in result
        assert "multi_agent_issue_count" in result
        assert "recommendation" in result
        assert isinstance(result["recommendation"], str)


class TestOptimize:
    """Test the optimization utilities."""

    def test_optimize_security_prompt(self):
        from optimize import optimize_security_prompt
        original = "You are a security reviewer."
        optimized = optimize_security_prompt(original)
        assert len(optimized) > len(original)
        assert "CRITICAL" in optimized
        assert "WARNING" in optimized

    def test_optimize_aggregator_context_excludes_diff(self):
        from optimize import optimize_aggregator_context
        state = {
            "diff": "huge diff content here...",
            "summary": "PR adds user deletion",
            "quality_review": '{"issues": []}',
            "security_review": '{"issues": []}',
        }
        context = optimize_aggregator_context(state)
        assert "huge diff content" not in context
        assert "PR adds user deletion" in context
        assert "Quality Review" in context

    def test_optimize_aggregator_handles_missing_reviews(self):
        from optimize import optimize_aggregator_context
        state = {"summary": "Small PR", "diff": "..."}
        context = optimize_aggregator_context(state)
        assert "Small PR" in context

    def test_should_skip_never_skips_quality(self):
        from optimize import should_skip_reviewer
        assert should_skip_reviewer("review_quality", {}) is False

    def test_should_skip_security_for_refactor(self):
        from optimize import should_skip_reviewer
        state = {
            "diff": "def calculate_total_price(items):\n    return sum(i.price for i in items)",
            "has_source_changes": True,
        }
        assert should_skip_reviewer("review_security", state) is True

    def test_should_not_skip_security_for_db_code(self):
        from optimize import should_skip_reviewer
        state = {
            "diff": 'session.execute(text("SELECT * FROM users"))',
            "has_source_changes": True,
        }
        assert should_skip_reviewer("review_security", state) is False

    def test_should_skip_tests_for_docs(self):
        from optimize import should_skip_reviewer
        state = {"diff": "# Updated README", "has_source_changes": False}
        assert should_skip_reviewer("review_tests", state) is True

    def test_no_todo_comments(self):
        for filename in ["evaluation.py", "optimize.py"]:
            filepath = os.path.join(
                os.path.dirname(__file__), "..", "expected_output", filename
            )
            with open(filepath) as f:
                content = f.read()
            assert "# TODO" not in content, f"All TODOs must be resolved in {filename}"
