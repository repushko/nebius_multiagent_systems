"""Pydantic models for the code reviewer output schemas.

These models define the structured output format for each agent role
in the multi-agent code reviewer pipeline.
"""

from typing import Literal
from pydantic import BaseModel, Field


class ReviewIssue(BaseModel):
    """A single issue found during code review."""

    file: str
    line: str
    severity: Literal["critical", "warning", "info"]
    description: str
    suggestion: str


class ReviewerOutput(BaseModel):
    """Output schema for individual reviewer agents."""

    issues: list[ReviewIssue]
    verdict: Literal["approve", "request_changes", "comment"]
    confidence: float = Field(ge=0, le=1)


class PRSummary(BaseModel):
    """Output schema for the PR summarizer agent."""

    summary: str
    changed_files: list[str]
    has_source_changes: bool
    has_security_relevant_changes: bool
    estimated_complexity: Literal["low", "medium", "high"]


class AggregatedReview(BaseModel):
    """Output schema for the aggregator agent."""

    summary: str
    quality_issues: list[ReviewIssue]
    security_issues: list[ReviewIssue]
    test_issues: list[ReviewIssue]
    overall_verdict: Literal["approve", "request_changes", "comment"]
    action_items: list[str]
