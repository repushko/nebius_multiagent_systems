State Management and Workflow Assembly

This lesson puts everything together. You have roles, boundaries, communication patterns, and an architecture. Now you define the shared state, implement the agent functions, wire the graph, and run the code reviewer end to end.

The goal is to build a working first version of the multi-agent code reviewer — from state design through a successful run on a real PR diff.

Why state management matters

Each agent in the code reviewer needs context to do its job. The quality reviewer needs the diff and the summary. The aggregator needs every reviewer's output. If state is managed poorly, agents either receive too little context (and produce shallow results) or too much (and waste tokens on irrelevant information).

State management also determines what survives between steps. If the summarizer produces a 500-word summary but you do not store it, the aggregator cannot reference it later. If you store every intermediate result, your state object grows and eventually hits context window limits.

Shared state vs. message passing

**Shared state.** All agents read from and write to a single state object. Each agent sees the full state (or a view of it) and updates the fields it owns. This is the approach LangGraph uses — the `StateGraph` has a typed state that flows through every node.

Advantages: simple to implement, easy to inspect, all data is in one place. Disadvantages: agents might see more than they need, and the state can grow large.

**Message passing.** Each agent receives only the specific inputs it needs, and its outputs are explicitly routed to the next agent. There is no shared state — agents communicate through messages.

Advantages: agents get exactly what they need, clear data flow. Disadvantages: more wiring code, harder to inspect the full picture.

For the code reviewer, we use shared state because it matches LangGraph's model and the workflow is small enough that state size is not a concern.

Defining the code reviewer's state

```python
from typing import TypedDict

class ReviewState(TypedDict):
    # Input
    diff: str
    pr_metadata: dict  # title, author, description, target branch

    # Summarizer output
    summary: str
    changed_files: list[dict]
    has_source_changes: bool
    has_security_relevant_changes: bool

    # Reviewer outputs
    quality_findings: list[dict]
    quality_verdict: str
    test_findings: list[dict]
    test_verdict: str
    security_findings: list[dict]
    security_verdict: str

    # Aggregator output
    final_review: str
    overall_verdict: str  # approve / request_changes / needs_discussion
    action_items: list[dict]
```

Each field has a clear owner — the agent that writes to it. No two agents write to the same field.

What each agent reads and writes

**PR Summarizer** reads `diff`, `pr_metadata`. Writes `summary`, `changed_files`, `has_source_changes`, `has_security_relevant_changes`.

**Quality Reviewer** reads `diff`, `summary`. Writes `quality_findings`, `quality_verdict`.

**Test Impact Reviewer** reads `diff`, `summary`. Writes `test_findings`, `test_verdict`.

**Security Reviewer** reads `diff`, `summary`. Writes `security_findings`, `security_verdict`.

**Final Aggregator** reads `summary`, all findings fields, all verdict fields. Writes `final_review`, `overall_verdict`, `action_items`.

Although the full state is technically available to every node, each agent's prompt should use only the fields it needs. Just because the state contains the security findings does not mean the quality reviewer should reference them.

Context window management

The diff is often the largest piece of context in the state. A large PR might have thousands of lines of diff, which can consume a significant portion of the model's context window.

Strategies:

- **Truncation.** If the diff exceeds a threshold (e.g., 8000 tokens), truncate it and note the review is partial.
- **Chunking.** Split the diff by file and send each file separately.
- **Summarization.** The summarizer processes the full diff, and specialist reviewers work from the summary plus targeted file excerpts.
- **Prioritization.** The summarizer ranks files by risk; reviewers focus on the top N files.

For the code reviewer, we start with a threshold check: if the diff is under 8000 tokens, send it in full. If it exceeds that, reviewers receive the summary plus the most relevant file diffs.

Implementing the agent functions

Each agent function follows the same pattern: read inputs from state, construct a prompt, call the LLM, parse the response, return state updates.

The summarizer:

```python
from langchain_core.messages import SystemMessage, HumanMessage

SUMMARIZER_PROMPT = """You are a PR summarizer. Given a code diff, produce a structured summary.

Your output must be valid JSON with these fields:
- summary: a 2-4 sentence description of what changed and why
- changed_files: a list of objects with {file, change_type, description}
- has_source_changes: boolean, true if any .py/.js/.ts/etc files changed
- has_security_relevant_changes: boolean, true if auth, crypto, input handling, or permissions code changed

Focus on intent, not just mechanics. "Added a new API endpoint for user deletion with authentication checks" is better than "Added 3 functions to users.py"."""

async def summarize_pr(state: ReviewState) -> dict:
    response = await llm.ainvoke([
        SystemMessage(content=SUMMARIZER_PROMPT),
        HumanMessage(content=f"PR: {state['pr_metadata'].get('title', 'Untitled')}\n"
                             f"Description: {state['pr_metadata'].get('description', 'No description')}\n\n"
                             f"Diff:\n{state['diff']}")
    ])
    parsed = json.loads(response.content)
    return {
        "summary": parsed["summary"],
        "changed_files": parsed["changed_files"],
        "has_source_changes": parsed["has_source_changes"],
        "has_security_relevant_changes": parsed["has_security_relevant_changes"],
    }
```

The code quality reviewer:

```python
QUALITY_PROMPT = """You are a code quality reviewer. Evaluate the PR for readability, maintainability, naming, code smells, and adherence to common conventions.

You do NOT evaluate security concerns, test coverage, or what the change does at a high level.

Your output must be valid JSON with:
- findings: list of {file, line_range, severity, description, suggestion}
  - severity is one of: critical, warning, info
- verdict: one of: pass, concerns, fail

Focus on concrete, actionable comments tied to specific code. Avoid vague praise or generic advice."""

async def review_quality(state: ReviewState) -> dict:
    response = await llm.ainvoke([
        SystemMessage(content=QUALITY_PROMPT),
        HumanMessage(content=f"Summary: {state['summary']}\n\nDiff:\n{state['diff']}")
    ])
    parsed = json.loads(response.content)
    return {
        "quality_findings": parsed["findings"],
        "quality_verdict": parsed["verdict"],
    }
```

The test impact and security reviewers follow the same pattern with different prompts. Each prompt explicitly states what the reviewer does and does not evaluate, and each requires structured JSON output.

Wiring the graph

```python
from langgraph.graph import StateGraph, START, END

graph = StateGraph(ReviewState)

# Add nodes
graph.add_node("summarizer", summarize_pr)
graph.add_node("quality_reviewer", review_quality)
graph.add_node("test_reviewer", review_tests)
graph.add_node("security_reviewer", review_security)
graph.add_node("aggregator", aggregate_reviews)

# Summarizer runs first
graph.add_edge(START, "summarizer")

# Conditional routing after summarizer
def route_reviewers(state: ReviewState) -> list[str]:
    targets = ["quality_reviewer"]
    if state.get("has_source_changes", True):
        targets.append("test_reviewer")
    if state.get("has_security_relevant_changes", True):
        targets.append("security_reviewer")
    return targets

graph.add_conditional_edges("summarizer", route_reviewers)

# All reviewers feed into aggregator
graph.add_edge("quality_reviewer", "aggregator")
graph.add_edge("test_reviewer", "aggregator")
graph.add_edge("security_reviewer", "aggregator")

# Aggregator produces final output
graph.add_edge("aggregator", END)

app = graph.compile()
```

Running the workflow

```python
import asyncio

async def review_pr(diff: str, title: str = "", description: str = "") -> dict:
    initial_state = {
        "diff": diff,
        "pr_metadata": {
            "title": title,
            "description": description,
        },
    }
    result = await app.ainvoke(initial_state)
    return {
        "final_review": result["final_review"],
        "overall_verdict": result["overall_verdict"],
        "action_items": result["action_items"],
    }

# Example usage
diff = open("example_pr.diff").read()
result = asyncio.run(review_pr(diff, title="Add user deletion endpoint"))
print(result["final_review"])
```

What the end-to-end run looks like

1. The orchestrator receives the diff and metadata.
2. The summarizer produces a structured summary and sets routing flags.
3. Based on the flags, the orchestrator dispatches the relevant reviewers in parallel.
4. Each reviewer applies its specialized analysis and produces findings in a consistent JSON format.
5. The aggregator combines all findings, synthesizes them into a coherent review, assigns a verdict, and produces prioritized action items.
6. The final review is returned.

At this point, you have a working multi-agent code reviewer — not just a list of separate agents, but a coordinated system with shared state, parallel execution, and conditional routing.

Handling failures

Things will go wrong. Here are the basics:

**JSON parsing failures.** Wrap `json.loads` in try/except. If parsing fails, retry the LLM call once with a note that the previous output was invalid JSON. If it fails again, record the raw output and continue with empty findings.

**Timeouts.** Set a timeout for each LLM call. If a reviewer times out, the aggregator should note that the review is incomplete.

**Large diffs.** Check the diff size before starting. If it exceeds your threshold, truncate or use the summarization strategy described above.

Practice: Build your first version

Instructions:

1. Define your state object with typed fields and clear ownership.
2. Implement each agent function with a system prompt and structured JSON output.
3. Wire the functions into a LangGraph graph with conditional routing.
4. Run the workflow on a sample PR diff (use a diff from one of your own repositories).
5. Inspect the output at each stage: summary, reviewer findings, final review.
6. Note any issues — we will address them in the remaining lessons.

Expert's example:

In my code reviewer, the shared workflow state stores PR metadata, the raw diff, the structured summary, routing flags, the outputs of each reviewer, and the final aggregated review. Each reviewer reads the diff and summary but writes only to its own findings and verdict fields.

I implemented the coordinator to: read the PR, call the summarizer, route the summary to the relevant specialist reviewers in parallel, wait for their outputs, pass all outputs to the aggregator, and return the final review.

At this point, I have a working orchestration for code review rather than a list of separate agents with no system around them.

Reflection

Run your workflow on two or three different PR diffs — one small, one medium, and one that touches multiple concerns. How does the quality of the output change? Where does the system produce strong results, and where does it fall short? Also consider: what would happen if two agents accidentally wrote to the same state field? In LangGraph, the last write wins — which means one agent's work gets silently overwritten. Clear field ownership prevents this.
