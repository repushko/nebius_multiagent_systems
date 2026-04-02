"""Pydantic models for the code reviewer output schemas.

These models define the structured output format for each agent role
in the multi-agent code reviewer pipeline.
"""

from typing import Literal
from pydantic import BaseModel, Field


# TODO 1: Define the ReviewIssue model
# Fields:
#   - file: str — path to the file
#   - line: str — line number or range (e.g., "42" or "42-50")
#   - severity: Literal["critical", "warning", "info"]
#   - description: str — what the issue is
#   - suggestion: str — how to fix it


# TODO 2: Define the ReviewerOutput model
# Fields:
#   - issues: list[ReviewIssue] — list of found issues
#   - verdict: Literal["approve", "request_changes", "comment"]
#   - confidence: float — between 0 and 1, use Field(ge=0, le=1)


# TODO 3: Define the PRSummary model
# Fields:
#   - summary: str — what the PR does
#   - changed_files: list[str] — list of changed file paths
#   - has_source_changes: bool — True if non-doc source files changed
#   - has_security_relevant_changes: bool — True if auth, db, input handling code changed
#   - estimated_complexity: Literal["low", "medium", "high"]


# TODO 4: Define the AggregatedReview model
# Fields:
#   - summary: str — overall PR summary
#   - quality_issues: list[ReviewIssue]
#   - security_issues: list[ReviewIssue]
#   - test_issues: list[ReviewIssue]
#   - overall_verdict: Literal["approve", "request_changes", "comment"]
#   - action_items: list[str] — prioritized list of things the author should do
