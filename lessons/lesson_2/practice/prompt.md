You are building a multi-agent code reviewer. In the previous practice, you created a single-agent baseline. Now you'll decompose the review task into specialized roles with clear boundaries.

The five roles are:
- **PR Summarizer**: Reads the diff, produces a structured summary with routing flags
- **Code Quality Reviewer**: Checks readability, naming, maintainability
- **Security Reviewer**: Checks for injection, secrets, auth issues
- **Test Coverage Reviewer**: Checks for missing or inadequate tests
- **Aggregator**: Combines all findings into a unified review

Do the following:

1. **Implement `models.py`** — define Pydantic models for the reviewer output schema:
   - `ReviewIssue`: file (str), line (str), severity (Literal["critical", "warning", "info"]), description (str), suggestion (str)
   - `ReviewerOutput`: issues (list[ReviewIssue]), verdict (Literal["approve", "request_changes", "comment"]), confidence (float, 0-1)
   - `PRSummary`: summary (str), changed_files (list[str]), has_source_changes (bool), has_security_relevant_changes (bool), estimated_complexity (Literal["low", "medium", "high"])
   - `AggregatedReview`: summary (str), quality_issues (list[ReviewIssue]), security_issues (list[ReviewIssue]), test_issues (list[ReviewIssue]), overall_verdict (Literal["approve", "request_changes", "comment"]), action_items (list[str])

2. **Implement `prompts.py`** — define system prompts for each agent role:
   - `SUMMARIZER_PROMPT`: instructs the agent to produce a JSON PRSummary. Must set routing flags (has_source_changes, has_security_relevant_changes) based on diff content.
   - `QUALITY_REVIEWER_PROMPT`: reviews code quality only. Must explicitly state it does NOT evaluate security or test coverage. Output JSON ReviewerOutput.
   - `SECURITY_REVIEWER_PROMPT`: reviews security only. Must explicitly state it does NOT evaluate code quality or test coverage. Output JSON ReviewerOutput.
   - `TEST_REVIEWER_PROMPT`: reviews test coverage only. Must explicitly state it does NOT evaluate code quality or security. Output JSON ReviewerOutput.
   - `AGGREGATOR_PROMPT`: combines all findings into AggregatedReview JSON. Must include conflict resolution rules.

   Each prompt must include an explicit exclusion list (what the agent does NOT cover).

Run `uv run pytest` and fix until all tests pass.
