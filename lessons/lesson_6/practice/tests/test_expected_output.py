"""Tests for Practice 6: Conflict resolution."""

import json
import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "expected_output"))


class TestConflictDetection:
    """Test the conflict detection module."""

    def test_detect_conflicts_exists(self):
        from conflict import detect_conflicts
        assert callable(detect_conflicts)

    def test_build_conflict_summary_exists(self):
        from conflict import build_conflict_summary
        assert callable(build_conflict_summary)

    def test_no_conflicts_when_all_agree(self):
        from conflict import detect_conflicts
        quality = json.dumps({"issues": [], "verdict": "approve", "confidence": 0.9})
        security = json.dumps({"issues": [], "verdict": "approve", "confidence": 0.8})
        test = json.dumps({"issues": [], "verdict": "approve", "confidence": 0.85})
        conflicts = detect_conflicts(quality, security, test)
        severity_conflicts = [c for c in conflicts if c["type"] == "severity_disagreement"]
        assert len(severity_conflicts) == 0

    def test_detects_severity_disagreement(self):
        from conflict import detect_conflicts
        quality = json.dumps({"issues": [], "verdict": "approve", "confidence": 0.9})
        security = json.dumps({
            "issues": [{"file": "users.py", "line": "25", "severity": "critical",
                        "description": "SQL injection", "suggestion": "Use params"}],
            "verdict": "request_changes",
            "confidence": 0.95,
        })
        conflicts = detect_conflicts(quality, security, "")
        severity_conflicts = [c for c in conflicts if c["type"] == "severity_disagreement"]
        assert len(severity_conflicts) >= 1
        assert "quality" in severity_conflicts[0]["reviewers"]
        assert "security" in severity_conflicts[0]["reviewers"]

    def test_detects_overlapping_concerns(self):
        from conflict import detect_conflicts
        quality = json.dumps({
            "issues": [{"file": "users.py", "line": "10", "severity": "warning",
                        "description": "Long function", "suggestion": "Split"}],
            "verdict": "comment", "confidence": 0.8,
        })
        security = json.dumps({
            "issues": [{"file": "users.py", "line": "25", "severity": "critical",
                        "description": "SQL injection", "suggestion": "Parameterize"}],
            "verdict": "request_changes", "confidence": 0.9,
        })
        conflicts = detect_conflicts(quality, security, "")
        overlap_conflicts = [c for c in conflicts if c["type"] == "overlapping_concern"]
        assert len(overlap_conflicts) >= 1

    def test_handles_none_reviews(self):
        from conflict import detect_conflicts
        quality = json.dumps({"issues": [], "verdict": "approve", "confidence": 0.9})
        conflicts = detect_conflicts(quality, None, None)
        assert isinstance(conflicts, list)

    def test_handles_empty_reviews(self):
        from conflict import detect_conflicts
        conflicts = detect_conflicts("", "", "")
        assert isinstance(conflicts, list)
        assert len(conflicts) == 0

    def test_build_summary_no_conflicts(self):
        from conflict import build_conflict_summary
        result = build_conflict_summary([])
        assert "no conflict" in result.lower() or result == ""

    def test_build_summary_with_conflicts(self):
        from conflict import build_conflict_summary
        conflicts = [
            {"type": "severity_disagreement", "description": "quality approves, security rejects",
             "reviewers": ["quality", "security"]},
        ]
        result = build_conflict_summary(conflicts)
        assert "severity_disagreement" in result
        assert len(result) > 20


class TestStateHasConflicts:
    """Test that ReviewState includes conflicts field."""

    def test_conflicts_field_exists(self):
        from state import ReviewState
        annotations = ReviewState.__annotations__
        assert "conflicts" in annotations, "ReviewState must have 'conflicts' field"


class TestAggregatorUsesConflicts:
    """Test that the aggregator node uses conflict detection."""

    def test_nodes_imports_conflict(self):
        filepath = os.path.join(
            os.path.dirname(__file__), "..", "expected_output", "nodes.py"
        )
        with open(filepath) as f:
            content = f.read()
        assert "from conflict import" in content or "import conflict" in content, \
            "nodes.py must import from conflict module"
        assert "detect_conflicts" in content, \
            "aggregate_node must use detect_conflicts"

    def test_no_todo_comments(self):
        for filename in ["conflict.py", "nodes.py", "state.py"]:
            filepath = os.path.join(
                os.path.dirname(__file__), "..", "expected_output", filename
            )
            with open(filepath) as f:
                content = f.read()
            assert "# TODO" not in content, f"All TODOs must be resolved in {filename}"
