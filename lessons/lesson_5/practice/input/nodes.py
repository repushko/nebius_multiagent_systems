"""Node functions for the code reviewer LangGraph workflow.

Each node function:
1. Reads relevant fields from the shared state
2. Constructs a prompt using the role-specific system prompt
3. Calls the LLM
4. Parses the JSON response
5. Returns a dict of state updates
"""

import json

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage

from state import ReviewState
from prompts import (
    SUMMARIZER_PROMPT,
    QUALITY_REVIEWER_PROMPT,
    SECURITY_REVIEWER_PROMPT,
    TEST_REVIEWER_PROMPT,
    AGGREGATOR_PROMPT,
)

MODEL = "claude-sonnet-4-20250514"


def _parse_json(content: str) -> dict:
    """Parse JSON from LLM response, handling markdown code fences."""
    if "```json" in content:
        content = content.split("```json")[1].split("```")[0]
    elif "```" in content:
        content = content.split("```")[1].split("```")[0]
    return json.loads(content.strip())


# TODO 1: Implement summarize_node
# - Create ChatAnthropic(model=MODEL, temperature=0)
# - Send SystemMessage(SUMMARIZER_PROMPT) + HumanMessage with the diff
# - Parse the JSON response using _parse_json
# - Return dict with keys: summary, changed_files, has_source_changes, has_security_relevant_changes
async def summarize_node(state: ReviewState) -> dict:
    pass


# TODO 2: Implement quality_review_node
# - Create ChatAnthropic instance
# - Send SystemMessage(QUALITY_REVIEWER_PROMPT) + HumanMessage with diff AND summary
# - Return dict with key: quality_review (the raw JSON string from the LLM)
async def quality_review_node(state: ReviewState) -> dict:
    pass


# TODO 3: Implement security_review_node
# - Same pattern as quality, but using SECURITY_REVIEWER_PROMPT
# - Return dict with key: security_review
async def security_review_node(state: ReviewState) -> dict:
    pass


# TODO 4: Implement test_review_node
# - Same pattern, using TEST_REVIEWER_PROMPT
# - Return dict with key: test_review
async def test_review_node(state: ReviewState) -> dict:
    pass


# TODO 5: Implement aggregate_node
# - Send SystemMessage(AGGREGATOR_PROMPT) + HumanMessage with:
#   summary, quality_review, security_review (if present), test_review (if present)
# - Parse JSON response
# - Return dict with keys: final_review (full JSON string), overall_verdict, action_items
async def aggregate_node(state: ReviewState) -> dict:
    pass
