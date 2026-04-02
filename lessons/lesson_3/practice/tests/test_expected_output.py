"""Tests for Practice 3: LangGraph skeleton setup."""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "expected_output"))


class TestReviewState:
    """Test the ReviewState TypedDict."""

    def test_state_is_typed_dict(self):
        from state import ReviewState
        import typing
        assert hasattr(ReviewState, "__annotations__"), "ReviewState must be a TypedDict"

    def test_state_has_input_fields(self):
        from state import ReviewState
        annotations = ReviewState.__annotations__
        assert "diff" in annotations, "ReviewState must have 'diff' field"
        assert "pr_metadata" in annotations, "ReviewState must have 'pr_metadata' field"

    def test_state_has_summarizer_fields(self):
        from state import ReviewState
        annotations = ReviewState.__annotations__
        assert "summary" in annotations
        assert "changed_files" in annotations
        assert "has_source_changes" in annotations
        assert "has_security_relevant_changes" in annotations

    def test_state_has_reviewer_fields(self):
        from state import ReviewState
        annotations = ReviewState.__annotations__
        assert "quality_review" in annotations
        assert "security_review" in annotations
        assert "test_review" in annotations

    def test_state_has_aggregator_fields(self):
        from state import ReviewState
        annotations = ReviewState.__annotations__
        assert "final_review" in annotations
        assert "overall_verdict" in annotations
        assert "action_items" in annotations


class TestGraph:
    """Test the LangGraph skeleton."""

    def test_graph_compiles(self):
        from graph import reviewer_graph
        assert reviewer_graph is not None

    def test_graph_has_all_nodes(self):
        from graph import reviewer_graph
        node_names = set(reviewer_graph.nodes.keys())
        expected = {"summarize", "review_quality", "review_security", "review_tests", "aggregate"}
        # LangGraph adds __start__ and __end__ nodes
        assert expected.issubset(node_names), f"Missing nodes: {expected - node_names}"

    def test_placeholder_functions_exist(self):
        import graph
        for name in ["summarize", "review_quality", "review_security", "review_tests", "aggregate"]:
            assert hasattr(graph, name), f"Function {name} must be defined"
            assert callable(getattr(graph, name)), f"{name} must be callable"

    def test_placeholder_functions_accept_state(self):
        import graph
        from state import ReviewState
        import inspect
        for name in ["summarize", "review_quality", "review_security", "review_tests", "aggregate"]:
            fn = getattr(graph, name)
            sig = inspect.signature(fn)
            params = list(sig.parameters.keys())
            assert len(params) >= 1, f"{name} must accept at least one parameter (state)"

    def test_no_todo_comments(self):
        for filename in ["state.py", "graph.py"]:
            filepath = os.path.join(
                os.path.dirname(__file__), "..", "expected_output", filename
            )
            with open(filepath) as f:
                content = f.read()
            assert "# TODO" not in content, f"All TODOs must be resolved in {filename}"
