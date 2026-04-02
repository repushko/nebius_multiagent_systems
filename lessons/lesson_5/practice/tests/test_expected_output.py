"""Tests for Practice 5: Full workflow implementation."""

import pytest
import sys
import os
import asyncio
import inspect

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "expected_output"))


class TestNodes:
    """Test node function structure."""

    def test_all_node_functions_exist(self):
        from nodes import (
            summarize_node, quality_review_node,
            security_review_node, test_review_node, aggregate_node,
        )
        for fn in [summarize_node, quality_review_node, security_review_node,
                    test_review_node, aggregate_node]:
            assert callable(fn)

    def test_all_nodes_are_async(self):
        from nodes import (
            summarize_node, quality_review_node,
            security_review_node, test_review_node, aggregate_node,
        )
        for fn in [summarize_node, quality_review_node, security_review_node,
                    test_review_node, aggregate_node]:
            assert asyncio.iscoroutinefunction(fn), f"{fn.__name__} must be async"

    def test_all_nodes_accept_state(self):
        from nodes import (
            summarize_node, quality_review_node,
            security_review_node, test_review_node, aggregate_node,
        )
        for fn in [summarize_node, quality_review_node, security_review_node,
                    test_review_node, aggregate_node]:
            sig = inspect.signature(fn)
            params = list(sig.parameters.keys())
            assert "state" in params, f"{fn.__name__} must accept 'state' parameter"

    def test_parse_json_helper(self):
        from nodes import _parse_json
        assert _parse_json('{"key": "value"}') == {"key": "value"}
        assert _parse_json('```json\n{"key": "value"}\n```') == {"key": "value"}
        assert _parse_json('Some text\n```\n{"key": "value"}\n```') == {"key": "value"}

    def test_model_constant_defined(self):
        from nodes import MODEL
        assert isinstance(MODEL, str)
        assert len(MODEL) > 0


class TestMain:
    """Test the main entry point."""

    def test_run_review_exists(self):
        from main import run_review
        assert asyncio.iscoroutinefunction(run_review)

    def test_main_exists(self):
        from main import main
        assert asyncio.iscoroutinefunction(main)

    def test_run_review_signature(self):
        from main import run_review
        sig = inspect.signature(run_review)
        params = sig.parameters
        assert "diff" in params
        assert "pr_metadata" in params


class TestGraphUsesRealNodes:
    """Test that graph.py imports from nodes.py."""

    def test_graph_imports_nodes(self):
        filepath = os.path.join(
            os.path.dirname(__file__), "..", "expected_output", "graph.py"
        )
        with open(filepath) as f:
            content = f.read()
        assert "from nodes import" in content, "graph.py must import from nodes.py"
        assert "def summarize" not in content or "summarize_node" in content, \
            "graph.py should use imported node functions, not placeholders"

    def test_no_todo_comments(self):
        for filename in ["nodes.py", "main.py", "graph.py"]:
            filepath = os.path.join(
                os.path.dirname(__file__), "..", "expected_output", filename
            )
            with open(filepath) as f:
                content = f.read()
            assert "# TODO" not in content, f"All TODOs must be resolved in {filename}"
