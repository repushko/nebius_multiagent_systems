You are building a multi-agent code reviewer with LangGraph. In previous practices, you created a single-agent baseline and defined role prompts and models. Now you'll set up the LangGraph skeleton.

Do the following:

1. **Implement `state.py`** — define the shared state for the workflow:
   - Create a `ReviewState` TypedDict with fields for:
     - Inputs: `diff` (str), `pr_metadata` (dict)
     - Summarizer output: `summary` (str), `changed_files` (list[str]), `has_source_changes` (bool), `has_security_relevant_changes` (bool)
     - Reviewer outputs: `quality_review` (str), `security_review` (str), `test_review` (str)
     - Aggregator output: `final_review` (str), `overall_verdict` (str), `action_items` (list[str])

2. **Implement `graph.py`** — create and compile the LangGraph workflow:
   - Import `StateGraph` and `START`, `END` from `langgraph.graph`
   - Create placeholder node functions (each takes state, returns empty dict)
   - Build the graph:
     - START → summarize
     - summarize → review_quality
     - summarize → review_security
     - summarize → review_tests
     - review_quality → aggregate
     - review_security → aggregate
     - review_tests → aggregate
     - aggregate → END
   - Compile the graph and export it as `reviewer_graph`

Run `uv run pytest` and fix until all tests pass.
