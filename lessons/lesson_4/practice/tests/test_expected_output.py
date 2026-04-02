"""Tests for Practice 4: Communication patterns and routing."""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "expected_output"))


class TestRouting:
    """Test the routing logic."""

    def test_route_reviewers_exists(self):
        from routing import route_reviewers
        assert callable(route_reviewers)

    def test_quality_always_included(self):
        from routing import route_reviewers
        state = {
            "has_source_changes": False,
            "has_security_relevant_changes": False,
        }
        result = route_reviewers(state)
        assert "review_quality" in result

    def test_docs_only_pr(self):
        """Docs-only PR should only run quality reviewer."""
        from routing import route_reviewers
        state = {
            "has_source_changes": False,
            "has_security_relevant_changes": False,
        }
        result = route_reviewers(state)
        assert result == ["review_quality"]

    def test_normal_source_pr(self):
        """Normal source PR should run quality + test reviewers."""
        from routing import route_reviewers
        state = {
            "has_source_changes": True,
            "has_security_relevant_changes": False,
        }
        result = route_reviewers(state)
        assert "review_quality" in result
        assert "review_tests" in result
        assert "review_security" not in result

    def test_security_relevant_pr(self):
        """Security-relevant PR should run all three reviewers."""
        from routing import route_reviewers
        state = {
            "has_source_changes": True,
            "has_security_relevant_changes": True,
        }
        result = route_reviewers(state)
        assert "review_quality" in result
        assert "review_security" in result
        assert "review_tests" in result

    def test_security_only_no_source(self):
        """PR with security changes but no source (unlikely but valid)."""
        from routing import route_reviewers
        state = {
            "has_source_changes": False,
            "has_security_relevant_changes": True,
        }
        result = route_reviewers(state)
        assert "review_quality" in result
        assert "review_security" in result
        assert "review_tests" not in result


class TestGraphWithRouting:
    """Test the graph uses conditional routing."""

    def test_graph_compiles(self):
        from graph import reviewer_graph
        assert reviewer_graph is not None

    def test_graph_has_all_nodes(self):
        from graph import reviewer_graph
        node_names = set(reviewer_graph.nodes.keys())
        expected = {"summarize", "review_quality", "review_security", "review_tests", "aggregate"}
        assert expected.issubset(node_names)

    def test_no_todo_comments(self):
        for filename in ["routing.py", "graph.py"]:
            filepath = os.path.join(
                os.path.dirname(__file__), "..", "expected_output", filename
            )
            with open(filepath) as f:
                content = f.read()
            assert "# TODO" not in content, f"All TODOs must be resolved in {filename}"
