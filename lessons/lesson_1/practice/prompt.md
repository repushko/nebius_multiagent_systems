You are starting a project to build an automated code reviewer. In this first practice, you'll create a single-agent baseline — one LLM call that reviews a PR diff across all dimensions (code quality, security, test coverage).

This baseline will later be compared against the multi-agent version to measure whether orchestration is worth the overhead.

Do the following:

1. **Review `sample_diffs.py`** — it contains three sample PR diffs you'll use throughout the module:
   - `SIMPLE_REFACTOR_DIFF`: A clean rename refactor (few issues expected)
   - `USER_DELETION_DIFF`: A user deletion endpoint with security and test concerns
   - `DOCS_ONLY_DIFF`: A documentation-only change (minimal review needed)

2. **Implement `single_agent.py`** — a single-agent code reviewer:
   - Create an async function `review_pr(diff: str, model: str = "anthropic/claude-sonnet-4-20250514") -> dict`
   - Use `langchain_anthropic.ChatAnthropic` to call the LLM
   - The system prompt should instruct the LLM to review the diff for: code quality, security issues, and test coverage gaps
   - The LLM must return structured JSON with:
     - `summary`: string — what the PR does
     - `quality_issues`: list of `{"file": str, "line": str, "severity": str, "description": str, "suggestion": str}`
     - `security_issues`: same format as quality_issues
     - `test_gaps`: same format as quality_issues
     - `verdict`: one of "approve", "request_changes", "comment"
   - Parse the JSON from the LLM response (handle markdown code fences)
   - Add a `main()` function that runs the reviewer on `USER_DELETION_DIFF` and prints the result

3. **Update `pyproject.toml`** — add `langchain-anthropic` to dependencies if missing

Run `uv run pytest` and fix until all tests pass.
