"""Single-agent code reviewer baseline.

This module implements a simple single-agent code reviewer that analyzes
a PR diff in one LLM call, covering quality, security, and test coverage.
"""

import asyncio
import json

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage

from sample_diffs import USER_DELETION_DIFF

REVIEW_SYSTEM_PROMPT = """You are an expert code reviewer. Analyze the given PR diff and provide a comprehensive review.

You must evaluate THREE dimensions:
1. **Code Quality**: readability, naming, maintainability, code smells, best practices
2. **Security**: SQL injection, XSS, hardcoded secrets, input validation, authentication issues
3. **Test Coverage**: missing tests, edge cases not covered, test quality concerns

Return your review as JSON (no markdown fences) with this exact structure:
{
    "summary": "Brief description of what the PR does",
    "quality_issues": [
        {"file": "path/to/file.py", "line": "42", "severity": "warning|critical|info", "description": "What's wrong", "suggestion": "How to fix it"}
    ],
    "security_issues": [...same format...],
    "test_gaps": [...same format...],
    "verdict": "approve|request_changes|comment"
}

Be specific — reference exact file paths and line numbers from the diff.
If no issues are found in a category, return an empty list for that category."""


async def review_pr(diff: str, model: str = "claude-sonnet-4-20250514") -> dict:
    """Review a PR diff using a single LLM call."""
    llm = ChatAnthropic(model=model, temperature=0)

    messages = [
        SystemMessage(content=REVIEW_SYSTEM_PROMPT),
        HumanMessage(content=f"Review this PR diff:\n\n{diff}"),
    ]

    response = await llm.ainvoke(messages)
    content = response.content

    # Handle possible markdown code fences
    if "```json" in content:
        content = content.split("```json")[1].split("```")[0]
    elif "```" in content:
        content = content.split("```")[1].split("```")[0]

    return json.loads(content.strip())


async def main():
    """Run the single-agent reviewer on a sample diff."""
    result = await review_pr(USER_DELETION_DIFF)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
