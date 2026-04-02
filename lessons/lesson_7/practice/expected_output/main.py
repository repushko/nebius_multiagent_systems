"""Entry point for the multi-agent code reviewer."""

import asyncio
import json

from sample_diffs import USER_DELETION_DIFF
from graph import reviewer_graph


async def run_review(diff: str, pr_metadata: dict | None = None) -> dict:
    """Run the multi-agent code reviewer on a PR diff."""
    initial_state = {
        "diff": diff,
        "pr_metadata": pr_metadata or {},
    }
    result = await reviewer_graph.ainvoke(initial_state)
    return result


async def main():
    """Run the code reviewer on a sample diff."""
    result = await run_review(
        USER_DELETION_DIFF,
        pr_metadata={"title": "Add user deletion endpoint", "author": "developer"},
    )
    print("=== Code Review Results ===\n")
    print(f"Verdict: {result.get('overall_verdict', 'N/A')}\n")
    print(f"Action Items:")
    for item in result.get("action_items", []):
        print(f"  - {item}")
    print(f"\nFull Review:\n{result.get('final_review', 'N/A')}")


if __name__ == "__main__":
    asyncio.run(main())
