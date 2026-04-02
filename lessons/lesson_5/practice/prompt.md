You are building a multi-agent code reviewer with LangGraph. In previous practices, you defined roles, prompts, state, and routing. Now you'll implement the actual agent node functions and run the pipeline end-to-end.

Do the following:

1. **Implement `nodes.py`** — the agent functions that power each graph node:
   - Each function follows the same pattern: read from state → build prompt → call LLM → parse JSON → return state updates
   - Use `langchain_anthropic.ChatAnthropic` with `temperature=0`
   - Use the prompts from `prompts.py` and parse output into the models from `models.py`

   Implement these functions:
   - `summarize_node(state: ReviewState) -> dict`: Sends the diff to the LLM with SUMMARIZER_PROMPT. Parses the JSON response into PRSummary fields. Returns dict with: summary, changed_files, has_source_changes, has_security_relevant_changes.
   - `quality_review_node(state: ReviewState) -> dict`: Sends diff + summary to LLM with QUALITY_REVIEWER_PROMPT. Returns dict with: quality_review (raw JSON string).
   - `security_review_node(state: ReviewState) -> dict`: Sends diff + summary to LLM with SECURITY_REVIEWER_PROMPT. Returns dict with: security_review (raw JSON string).
   - `test_review_node(state: ReviewState) -> dict`: Sends diff + summary to LLM with TEST_REVIEWER_PROMPT. Returns dict with: test_review (raw JSON string).
   - `aggregate_node(state: ReviewState) -> dict`: Sends summary + all review outputs to LLM with AGGREGATOR_PROMPT. Returns dict with: final_review, overall_verdict, action_items.

   Add a helper function `_parse_json(content: str) -> dict` to handle markdown code fences in LLM responses.

2. **Implement `main.py`** — the entry point:
   - Import the graph from `graph.py` and sample diffs from `sample_diffs.py`
   - Create an async `run_review(diff: str, pr_metadata: dict | None = None) -> dict` function
   - Create an async `main()` that runs the reviewer on USER_DELETION_DIFF and prints the result
   - Add `if __name__ == "__main__"` block

3. **Update `graph.py`** — replace placeholder functions with real node functions from `nodes.py`

Run `uv run pytest` and fix until all tests pass.
