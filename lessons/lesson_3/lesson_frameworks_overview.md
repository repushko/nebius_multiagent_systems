Frameworks Overview

This lesson surveys the most popular frameworks for building multi-agent systems. You have designed roles for your code reviewer — now you need to pick the tooling to bring them to life.

The goal is to understand what each major framework offers, where it shines, and where it falls short — so you can make an informed choice for your project.

Why use a framework at all

You can build a multi-agent system from scratch using raw API calls. Define a function for each agent, pass messages between them, and write your own orchestration loop. For simple systems, this works fine.

But as complexity grows — parallel execution, state management, conditional routing, error recovery — you end up reimplementing the same patterns every framework already provides. A framework gives you these patterns out of the box and lets you focus on the agents themselves rather than the plumbing.

That said, frameworks add their own complexity. They have learning curves, opinions about how things should work, and abstractions that may not fit your use case. The goal is to find the right level of tooling for your project — not to use the most feature-rich framework available.

LangGraph

LangGraph is part of the LangChain ecosystem and models agent workflows as directed graphs. Each node is a processing step (an agent call, a tool invocation, a decision point), and edges define how data flows between them.

Strengths:
- Explicit graph structure makes workflows visible and debuggable.
- Built-in support for conditional edges, parallel branches, and cycles.
- State management is first-class — each graph has a typed state object that nodes read from and write to.
- Good integration with LangChain's model abstractions, but also works independently.
- Visual tools like LangGraph Studio let you inspect and debug workflows.

Weaknesses:
- The graph abstraction can feel heavy for simple workflows.
- LangChain's broader ecosystem has a reputation for being complex and fast-moving, which can mean breaking changes between versions.
- If you are not already in the LangChain ecosystem, the learning curve includes understanding both LangGraph and LangChain's base concepts.

Best for: workflows with well-defined steps, conditional logic, and shared state. Strong choice for the code reviewer because the review pipeline has a clear graph structure (summarizer → parallel reviewers → aggregator).

CrewAI

CrewAI takes a role-based approach where you define agents with roles, goals, and backstories, then organize them into a "crew" that collaborates on tasks.

Strengths:
- Intuitive mental model — you define agents like team members with roles.
- Low barrier to entry. Getting a basic crew running is straightforward.
- Built-in support for sequential and hierarchical task delegation.
- Good for prototyping when you want to see results quickly.

Weaknesses:
- Less control over the exact execution flow compared to graph-based frameworks.
- The abstraction can feel limiting when you need fine-grained routing or complex conditional logic.
- Debugging can be harder because the framework makes more decisions for you.

Best for: projects where the role-based metaphor fits naturally and you want fast iteration. Works well for the code reviewer if you prefer a higher-level abstraction.

Autogen

Autogen (by Microsoft) focuses on multi-agent conversations. Agents are defined as participants in a group chat, and the framework manages turn-taking, message routing, and termination conditions.

Strengths:
- Conversational model is natural for tasks that involve discussion, debate, or iterative refinement.
- Supports complex multi-turn interactions between agents.
- Good for scenarios where agents need to challenge or build on each other's outputs.

Weaknesses:
- The conversational paradigm does not map well to pipeline-style workflows like our code reviewer.
- Can be harder to control execution order and guarantee that all agents contribute.
- The group chat model can produce excessive back-and-forth that wastes tokens.

Best for: tasks that genuinely benefit from agent discussion, like brainstorming or iterative refinement. Less ideal for the code reviewer, where each agent has a distinct job and does not need to discuss findings with the others.

OpenAI Agents SDK

OpenAI's Agents SDK provides primitives for building agent workflows with tool use, handoffs between agents, and guardrails.

Strengths:
- Tight integration with OpenAI models.
- Simple agent definition with instructions, tools, and handoff targets.
- Built-in tracing and debugging support.
- Handoff mechanism makes agent-to-agent delegation straightforward.

Weaknesses:
- Closely tied to the OpenAI ecosystem — less flexibility if you want to use other model providers.
- Newer than other frameworks, so the community and documentation are still growing.

Best for: teams already using OpenAI models who want a clean, integrated agent development experience.

Other frameworks worth knowing

**Semantic Kernel** (Microsoft) — an SDK for integrating LLMs into applications, with plugin-based extensibility and multi-agent orchestration support. Strong enterprise integration with Azure.

**Haystack** (deepset) — a framework originally built for search and retrieval pipelines, now supporting agent-based workflows. Good if your agents need heavy document retrieval.

**DSPy** — a framework focused on optimizing LLM programs through compilation rather than manual prompt engineering. Different paradigm from the others, but worth knowing.

The landscape changes fast. New frameworks appear regularly, and existing ones evolve. The principles you learn in this module — role decomposition, state management, orchestration patterns — apply regardless of which framework you use.

Choosing a framework for the code reviewer

For the code reviewer project, we will use LangGraph. Here is the reasoning:

1. The code review pipeline has a clear graph structure: summarizer → parallel reviewers → aggregator. LangGraph's directed graph model maps directly to this.
2. We need shared state (the PR diff, the summary, reviewer outputs) that multiple nodes read and write. LangGraph's typed state management handles this cleanly.
3. We need conditional routing (skip the security reviewer for documentation-only PRs, escalate critical findings). Conditional edges in LangGraph make this explicit.
4. LangGraph's visual tooling helps us debug and understand the workflow as we build it.

If you prefer a different framework for your project, the concepts in the remaining lessons still apply. The orchestration patterns, state management strategies, and quality evaluation approaches are framework-agnostic.

Setting up LangGraph

To install LangGraph and its dependencies:

```bash
pip install langgraph langchain-core langchain-openai
```

Or if you prefer Anthropic models:

```bash
pip install langgraph langchain-core langchain-anthropic
```

A minimal LangGraph workflow looks like this:

```python
from langgraph.graph import StateGraph, START, END
from typing import TypedDict

class ReviewState(TypedDict):
    diff: str
    summary: str
    quality_review: str
    security_review: str
    test_review: str
    final_review: str

graph = StateGraph(ReviewState)

# Add nodes (we'll implement these in later lessons)
graph.add_node("summarizer", summarize_pr)
graph.add_node("quality_reviewer", review_quality)
graph.add_node("security_reviewer", review_security)
graph.add_node("test_reviewer", review_tests)
graph.add_node("aggregator", aggregate_reviews)

# Define edges
graph.add_edge(START, "summarizer")
graph.add_edge("summarizer", "quality_reviewer")
graph.add_edge("summarizer", "security_reviewer")
graph.add_edge("summarizer", "test_reviewer")
graph.add_edge("quality_reviewer", "aggregator")
graph.add_edge("security_reviewer", "aggregator")
graph.add_edge("test_reviewer", "aggregator")
graph.add_edge("aggregator", END)

app = graph.compile()
```

This skeleton defines the structure. Each node function will receive the current state and return updates to it. We will implement the actual agent logic in later lessons.

Practice: Set up your environment

Instructions:

1. Install LangGraph and your preferred model library (langchain-openai or langchain-anthropic).
2. Create a new Python project for your code reviewer (or alternative project).
3. Copy the minimal graph skeleton above into a file called `graph.py`.
4. Run it to verify the imports work and the graph compiles without errors.
5. If you chose a different framework, install it and create an equivalent skeleton with placeholder nodes for your roles.

Reflection

Every framework makes trade-offs between flexibility and convenience. LangGraph gives you explicit control over the execution graph but requires you to define every edge. CrewAI gives you a higher-level abstraction but makes more decisions for you. Consider: which trade-off matters more for your project? Would you rather see every detail of the flow, or get something running faster and refine later?
