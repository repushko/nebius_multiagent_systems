"""Entry point for the multi-agent code reviewer."""

import asyncio
import json

from sample_diffs import USER_DELETION_DIFF


# TODO 1: Implement run_review
# - Import reviewer_graph from graph
# - Create an async function run_review(diff: str, pr_metadata: dict | None = None) -> dict
# - Build initial state with diff and pr_metadata (default to empty dict)
# - Invoke the graph with: result = await reviewer_graph.ainvoke(initial_state)
# - Return the result


# TODO 2: Implement main
# - Create an async function main()
# - Call run_review with USER_DELETION_DIFF and metadata {"title": "Add user deletion endpoint", "author": "developer"}
# - Print the final_review, overall_verdict, and action_items from the result
# - Add if __name__ == "__main__": asyncio.run(main())
