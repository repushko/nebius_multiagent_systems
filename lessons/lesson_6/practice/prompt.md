You are building a multi-agent code reviewer with LangGraph. In previous practices, you implemented the full pipeline. Now you'll add conflict detection — when reviewers disagree, the system should surface the conflict rather than hide it.

Do the following:

1. **Implement `conflict.py`** — conflict detection and resolution logic:
   - Create `detect_conflicts(quality_review: str, security_review: str, test_review: str) -> list[dict]` that:
     - Parses each review JSON string (handle None/empty gracefully)
     - Detects severity disagreements: one reviewer says "approve" while another says "request_changes"
     - Detects overlapping file concerns: multiple reviewers flag the same file
     - Returns a list of conflict dicts with: `type` ("severity_disagreement" or "overlapping_concern"), `description`, `reviewers` (list of reviewer names involved)
   - Create `build_conflict_summary(conflicts: list[dict]) -> str` that produces a human-readable summary of all conflicts

2. **Update `nodes.py`** — modify the `aggregate_node` to:
   - Import and call `detect_conflicts` before aggregation
   - If conflicts are found, append the conflict summary to the human message sent to the aggregator LLM
   - Store detected conflicts in the state

3. **Update `state.py`** — add a `conflicts` field (list[dict]) to ReviewState

Run `uv run pytest` and fix until all tests pass.
