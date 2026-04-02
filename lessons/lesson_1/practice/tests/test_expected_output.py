"""Tests for Practice 1: Single-agent code reviewer baseline."""

import json
import pytest
import sys
import os

# Add expected_output to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "expected_output"))


class TestSingleAgentStructure:
    """Test that single_agent.py has the correct structure."""

    def test_module_imports(self):
        """Test that the module can be imported."""
        import single_agent
        assert hasattr(single_agent, "review_pr")
        assert hasattr(single_agent, "main")
        assert hasattr(single_agent, "REVIEW_SYSTEM_PROMPT")

    def test_review_pr_is_async(self):
        """Test that review_pr is an async function."""
        import single_agent
        import asyncio
        assert asyncio.iscoroutinefunction(single_agent.review_pr)

    def test_main_is_async(self):
        """Test that main is an async function."""
        import single_agent
        import asyncio
        assert asyncio.iscoroutinefunction(single_agent.main)

    def test_system_prompt_covers_three_dimensions(self):
        """Test that the system prompt mentions quality, security, and tests."""
        import single_agent
        prompt = single_agent.REVIEW_SYSTEM_PROMPT.lower()
        assert "quality" in prompt, "System prompt must mention code quality"
        assert "security" in prompt, "System prompt must mention security"
        assert "test" in prompt, "System prompt must mention test coverage"

    def test_system_prompt_requires_json(self):
        """Test that the system prompt asks for JSON output."""
        import single_agent
        prompt = single_agent.REVIEW_SYSTEM_PROMPT.lower()
        assert "json" in prompt, "System prompt must require JSON output"

    def test_system_prompt_defines_verdict(self):
        """Test that the system prompt defines verdict values."""
        import single_agent
        prompt = single_agent.REVIEW_SYSTEM_PROMPT
        assert "approve" in prompt
        assert "request_changes" in prompt

    def test_system_prompt_defines_output_fields(self):
        """Test that the system prompt defines the required output fields."""
        import single_agent
        prompt = single_agent.REVIEW_SYSTEM_PROMPT
        assert "summary" in prompt
        assert "quality_issues" in prompt
        assert "security_issues" in prompt
        assert "test_gaps" in prompt
        assert "verdict" in prompt

    def test_review_pr_default_model(self):
        """Test that review_pr has a default model parameter."""
        import inspect
        import single_agent
        sig = inspect.signature(single_agent.review_pr)
        params = sig.parameters
        assert "diff" in params, "review_pr must accept a 'diff' parameter"
        assert "model" in params, "review_pr must accept a 'model' parameter"
        assert params["model"].default != inspect.Parameter.empty, "model should have a default value"

    def test_no_todo_comments(self):
        """Test that no TODO comments remain."""
        import single_agent
        source_file = os.path.join(
            os.path.dirname(__file__), "..", "expected_output", "single_agent.py"
        )
        with open(source_file) as f:
            content = f.read()
        assert "# TODO" not in content, "All TODO comments must be resolved"


class TestSampleDiffs:
    """Test that sample_diffs.py is properly structured."""

    def test_sample_diffs_imports(self):
        """Test that sample diffs can be imported."""
        import sample_diffs
        assert hasattr(sample_diffs, "SIMPLE_REFACTOR_DIFF")
        assert hasattr(sample_diffs, "USER_DELETION_DIFF")
        assert hasattr(sample_diffs, "DOCS_ONLY_DIFF")

    def test_diffs_are_nonempty_strings(self):
        """Test that all diffs are non-empty strings."""
        import sample_diffs
        for name in ["SIMPLE_REFACTOR_DIFF", "USER_DELETION_DIFF", "DOCS_ONLY_DIFF"]:
            diff = getattr(sample_diffs, name)
            assert isinstance(diff, str), f"{name} must be a string"
            assert len(diff) > 50, f"{name} must be a non-trivial diff"

    def test_user_deletion_diff_has_security_issues(self):
        """Test that USER_DELETION_DIFF contains patterns a security reviewer would flag."""
        import sample_diffs
        diff = sample_diffs.USER_DELETION_DIFF
        assert "DELETE" in diff or "delete" in diff, "Diff should contain deletion operations"
