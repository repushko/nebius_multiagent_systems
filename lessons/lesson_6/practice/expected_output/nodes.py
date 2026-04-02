"""Node functions for the code reviewer LangGraph workflow."""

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
from conflict import detect_conflicts, build_conflict_summary

MODEL = "claude-sonnet-4-20250514"


def _parse_json(content: str) -> dict:
    """Parse JSON from LLM response, handling markdown code fences."""
    if "```json" in content:
        content = content.split("```json")[1].split("```")[0]
    elif "```" in content:
        content = content.split("```")[1].split("```")[0]
    return json.loads(content.strip())


async def summarize_node(state: ReviewState) -> dict:
    """Summarize the PR diff and set routing flags."""
    llm = ChatAnthropic(model=MODEL, temperature=0)
    messages = [
        SystemMessage(content=SUMMARIZER_PROMPT),
        HumanMessage(content=f"Summarize this PR diff:\n\n{state['diff']}"),
    ]
    response = await llm.ainvoke(messages)
    parsed = _parse_json(response.content)
    return {
        "summary": parsed["summary"],
        "changed_files": parsed["changed_files"],
        "has_source_changes": parsed["has_source_changes"],
        "has_security_relevant_changes": parsed["has_security_relevant_changes"],
    }


async def quality_review_node(state: ReviewState) -> dict:
    """Review code quality."""
    llm = ChatAnthropic(model=MODEL, temperature=0)
    messages = [
        SystemMessage(content=QUALITY_REVIEWER_PROMPT),
        HumanMessage(
            content=f"PR Summary:\n{state['summary']}\n\nDiff:\n{state['diff']}"
        ),
    ]
    response = await llm.ainvoke(messages)
    return {"quality_review": response.content}


async def security_review_node(state: ReviewState) -> dict:
    """Review security concerns."""
    llm = ChatAnthropic(model=MODEL, temperature=0)
    messages = [
        SystemMessage(content=SECURITY_REVIEWER_PROMPT),
        HumanMessage(
            content=f"PR Summary:\n{state['summary']}\n\nDiff:\n{state['diff']}"
        ),
    ]
    response = await llm.ainvoke(messages)
    return {"security_review": response.content}


async def test_review_node(state: ReviewState) -> dict:
    """Review test coverage."""
    llm = ChatAnthropic(model=MODEL, temperature=0)
    messages = [
        SystemMessage(content=TEST_REVIEWER_PROMPT),
        HumanMessage(
            content=f"PR Summary:\n{state['summary']}\n\nDiff:\n{state['diff']}"
        ),
    ]
    response = await llm.ainvoke(messages)
    return {"test_review": response.content}


async def aggregate_node(state: ReviewState) -> dict:
    """Aggregate all review findings with conflict detection."""
    llm = ChatAnthropic(model=MODEL, temperature=0)

    # Detect conflicts between reviewers
    conflicts = detect_conflicts(
        state.get("quality_review", ""),
        state.get("security_review", ""),
        state.get("test_review", ""),
    )

    review_data = f"PR Summary:\n{state['summary']}\n\n"
    review_data += f"Quality Review:\n{state.get('quality_review', 'Not available')}\n\n"
    review_data += f"Security Review:\n{state.get('security_review', 'Not available')}\n\n"
    review_data += f"Test Review:\n{state.get('test_review', 'Not available')}"

    if conflicts:
        conflict_summary = build_conflict_summary(conflicts)
        review_data += f"\n\n--- CONFLICT ALERT ---\n{conflict_summary}\n"
        review_data += "You MUST address these conflicts explicitly in your review."

    messages = [
        SystemMessage(content=AGGREGATOR_PROMPT),
        HumanMessage(content=review_data),
    ]
    response = await llm.ainvoke(messages)
    parsed = _parse_json(response.content)
    return {
        "final_review": response.content,
        "overall_verdict": parsed["overall_verdict"],
        "action_items": parsed.get("action_items", []),
        "conflicts": conflicts,
    }
