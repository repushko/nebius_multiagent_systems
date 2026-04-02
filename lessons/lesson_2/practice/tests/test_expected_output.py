"""Tests for Practice 2: Role decomposition and prompts."""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "expected_output"))


class TestModels:
    """Test that Pydantic models are correctly defined."""

    def test_review_issue_model(self):
        from models import ReviewIssue
        issue = ReviewIssue(
            file="test.py", line="42", severity="warning",
            description="Bad naming", suggestion="Rename to snake_case"
        )
        assert issue.file == "test.py"
        assert issue.severity == "warning"

    def test_review_issue_severity_validation(self):
        from models import ReviewIssue
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            ReviewIssue(
                file="test.py", line="1", severity="invalid",
                description="x", suggestion="y"
            )

    def test_reviewer_output_model(self):
        from models import ReviewerOutput, ReviewIssue
        output = ReviewerOutput(
            issues=[
                ReviewIssue(file="a.py", line="1", severity="info", description="x", suggestion="y")
            ],
            verdict="approve",
            confidence=0.9,
        )
        assert output.verdict == "approve"
        assert 0 <= output.confidence <= 1

    def test_reviewer_output_confidence_bounds(self):
        from models import ReviewerOutput
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            ReviewerOutput(issues=[], verdict="approve", confidence=1.5)
        with pytest.raises(ValidationError):
            ReviewerOutput(issues=[], verdict="approve", confidence=-0.1)

    def test_pr_summary_model(self):
        from models import PRSummary
        summary = PRSummary(
            summary="Adds user deletion",
            changed_files=["users.py"],
            has_source_changes=True,
            has_security_relevant_changes=True,
            estimated_complexity="medium",
        )
        assert summary.has_source_changes is True
        assert summary.estimated_complexity == "medium"

    def test_pr_summary_complexity_validation(self):
        from models import PRSummary
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            PRSummary(
                summary="x", changed_files=[], has_source_changes=True,
                has_security_relevant_changes=False, estimated_complexity="extreme"
            )

    def test_aggregated_review_model(self):
        from models import AggregatedReview, ReviewIssue
        review = AggregatedReview(
            summary="PR review",
            quality_issues=[],
            security_issues=[
                ReviewIssue(file="a.py", line="1", severity="critical", description="SQLi", suggestion="Use params")
            ],
            test_issues=[],
            overall_verdict="request_changes",
            action_items=["Fix SQL injection"],
        )
        assert review.overall_verdict == "request_changes"
        assert len(review.action_items) == 1


class TestPrompts:
    """Test that prompts are properly defined with exclusion lists."""

    def test_all_prompts_defined(self):
        from prompts import (
            SUMMARIZER_PROMPT, QUALITY_REVIEWER_PROMPT,
            SECURITY_REVIEWER_PROMPT, TEST_REVIEWER_PROMPT,
            AGGREGATOR_PROMPT,
        )
        for prompt in [SUMMARIZER_PROMPT, QUALITY_REVIEWER_PROMPT,
                       SECURITY_REVIEWER_PROMPT, TEST_REVIEWER_PROMPT,
                       AGGREGATOR_PROMPT]:
            assert len(prompt) > 100, "Each prompt must be substantive (>100 chars)"

    def test_summarizer_exclusions(self):
        from prompts import SUMMARIZER_PROMPT
        prompt_lower = SUMMARIZER_PROMPT.lower()
        assert "not" in prompt_lower and ("quality" in prompt_lower or "security" in prompt_lower), \
            "Summarizer prompt must have exclusion list"

    def test_quality_reviewer_exclusions(self):
        from prompts import QUALITY_REVIEWER_PROMPT
        prompt_lower = QUALITY_REVIEWER_PROMPT.lower()
        assert "not" in prompt_lower and "security" in prompt_lower, \
            "Quality reviewer must explicitly exclude security"

    def test_security_reviewer_exclusions(self):
        from prompts import SECURITY_REVIEWER_PROMPT
        prompt_lower = SECURITY_REVIEWER_PROMPT.lower()
        assert "not" in prompt_lower and "quality" in prompt_lower, \
            "Security reviewer must explicitly exclude quality"

    def test_test_reviewer_exclusions(self):
        from prompts import TEST_REVIEWER_PROMPT
        prompt_lower = TEST_REVIEWER_PROMPT.lower()
        assert "not" in prompt_lower and "security" in prompt_lower, \
            "Test reviewer must explicitly exclude security"

    def test_aggregator_has_conflict_rules(self):
        from prompts import AGGREGATOR_PROMPT
        prompt_lower = AGGREGATOR_PROMPT.lower()
        assert "critical" in prompt_lower, "Aggregator must mention critical severity handling"
        assert "conflict" in prompt_lower or "disagree" in prompt_lower, \
            "Aggregator must mention conflict resolution"

    def test_prompts_require_json_output(self):
        from prompts import (
            SUMMARIZER_PROMPT, QUALITY_REVIEWER_PROMPT,
            SECURITY_REVIEWER_PROMPT, TEST_REVIEWER_PROMPT,
            AGGREGATOR_PROMPT,
        )
        for name, prompt in [
            ("SUMMARIZER", SUMMARIZER_PROMPT),
            ("QUALITY", QUALITY_REVIEWER_PROMPT),
            ("SECURITY", SECURITY_REVIEWER_PROMPT),
            ("TEST", TEST_REVIEWER_PROMPT),
            ("AGGREGATOR", AGGREGATOR_PROMPT),
        ]:
            assert "json" in prompt.lower(), f"{name} prompt must require JSON output"

    def test_no_todo_comments(self):
        for filename in ["models.py", "prompts.py"]:
            filepath = os.path.join(
                os.path.dirname(__file__), "..", "expected_output", filename
            )
            with open(filepath) as f:
                content = f.read()
            assert "# TODO" not in content, f"All TODO comments must be resolved in {filename}"
