You are building a multi-agent code reviewer with LangGraph. In previous practices, you built the full pipeline with conflict resolution. Now you'll evaluate it against the single-agent baseline and optimize.

Do the following:

1. **Implement `evaluation.py`** — an evaluation framework:
   - Create `evaluate_review(review: dict, expected_issues: list[dict]) -> dict` that scores a review on:
     - `precision`: what fraction of reported issues are real (match expected issues by file)
     - `recall`: what fraction of expected issues were found
     - `specificity_score`: average score (0-1) based on whether issues reference specific files and lines
     - `actionability_score`: average score (0-1) based on whether issues have concrete suggestions
   - Create `create_test_cases() -> list[dict]` that returns 3 test cases:
     - Each has: `name`, `diff` (from sample_diffs), `expected_issues` (list of dicts with file, severity, category)
     - Case 1: SIMPLE_REFACTOR_DIFF — expect 0-1 minor quality issues, no security issues
     - Case 2: USER_DELETION_DIFF — expect critical security issues (SQL injection), test gaps
     - Case 3: DOCS_ONLY_DIFF — expect no issues or only info-level
   - Create `compare_approaches(single_result: dict, multi_result: dict) -> dict` that compares:
     - Number of issues found by each
     - Whether security critical issues were caught
     - Produces a `recommendation` string

2. **Implement `optimize.py`** — three targeted optimizations:
   - `optimize_security_prompt(original_prompt: str) -> str`: Adds explicit severity criteria to the security reviewer prompt — CRITICAL for exploitable vulnerabilities only, WARNING for risky patterns, filter out INFO level
   - `optimize_aggregator_context(state: dict) -> str`: Builds aggregator input WITHOUT the full diff (saves tokens), only includes summary + reviewer outputs
   - `should_skip_reviewer(reviewer: str, state: dict) -> bool`: Smarter skip logic — skip security reviewer for refactor-only PRs (no new endpoints, no db queries), skip test reviewer for docs-only PRs

Run `uv run pytest` and fix until all tests pass.
