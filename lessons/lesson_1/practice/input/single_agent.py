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


# TODO 1: Implement the review_pr function
# Create an async function `review_pr` that:
# - Takes `diff: str` and `model: str = "claude-sonnet-4-20250514"` as parameters
# - Returns a dict with the review results
# - Creates a ChatAnthropic instance with the model and temperature=0
# - Sends the system prompt and the diff as a human message
# - Parses the JSON response (handle possible markdown code fences with ```json)
# - Returns the parsed dict


# TODO 2: Implement the main function
# Create an async function `main` that:
# - Calls review_pr with USER_DELETION_DIFF
# - Prints the result as formatted JSON (indent=2)
# Add an `if __name__ == "__main__"` block that runs main()
