Communication Patterns and System Architecture

This lesson covers two tightly related questions: how do agents communicate at runtime, and what overall architecture organizes the system? Communication patterns define the micro-level interactions; architecture defines the macro-level coordination structure. Together they determine how your multi-agent system actually runs.

The goal is to design the execution flow and choose the coordination architecture for the code reviewer.

Communication patterns

There are four fundamental patterns for how agents communicate. Most real systems combine several of them.

**Sequential.** Agents run one after another. Agent A finishes, then Agent B starts with A's output, then Agent C starts with B's output. This is the simplest pattern — easy to understand, easy to debug. The downside is latency: total time is the sum of all agents.

**Parallel.** Multiple agents run at the same time on the same or different inputs. They do not depend on each other's outputs. This reduces latency — total time is the slowest agent, not the sum. The downside is that you need a way to collect all results before proceeding.

**Hierarchical.** A coordinator agent decides which sub-agents to call and in what order. The coordinator may also inspect intermediate results and adjust the plan. This adds flexibility but introduces a bottleneck at the coordinator.

**Conditional.** Some agents run only if certain conditions are met. For example, the security reviewer might only run if the diff touches authentication code, or an escalation agent might only run if a critical issue is found. This saves tokens and reduces noise but requires routing logic.

Parallel communication in the code reviewer

Parallel communication is the biggest performance win in multi-agent systems. In the code reviewer, the code quality reviewer, test impact reviewer, and security reviewer are independent. Each receives the same inputs (diff + summary) and produces its own findings. Running them in parallel means the total time for this phase is the slowest reviewer, not the sum of all three.

In LangGraph, parallel execution happens naturally when you add edges from one node to multiple downstream nodes:

```python
# After summarizer, all three reviewers start
graph.add_edge("summarizer", "quality_reviewer")
graph.add_edge("summarizer", "security_reviewer")
graph.add_edge("summarizer", "test_reviewer")

# All three must finish before aggregator starts
graph.add_edge("quality_reviewer", "aggregator")
graph.add_edge("security_reviewer", "aggregator")
graph.add_edge("test_reviewer", "aggregator")
```

LangGraph will automatically run the three reviewers in parallel and wait for all of them before starting the aggregator.

Conditional communication in the code reviewer

Conditional execution saves tokens and reduces noise by skipping irrelevant analysis. Useful conditions for the code reviewer include:

- Skip the security reviewer if the PR only changes documentation or configuration files.
- Skip the test impact reviewer if no source code was modified.
- Trigger an escalation agent if the security reviewer flags a critical issue.

In LangGraph, conditional routing uses conditional edges:

```python
def route_after_summary(state: ReviewState) -> list[str]:
    """Decide which reviewers to run based on the summary."""
    reviewers = ["quality_reviewer"]  # always run quality

    if state["has_source_changes"]:
        reviewers.append("test_reviewer")

    if state["has_security_relevant_changes"]:
        reviewers.append("security_reviewer")

    return reviewers

graph.add_conditional_edges("summarizer", route_after_summary)
```

The code reviewer's execution flow

Combining these patterns, the code reviewer uses a mixed flow:

1. **Sequential**: The PR summarizer runs first because all other agents need its output.
2. **Conditional**: Based on the summary, the orchestrator decides which reviewers to run. Documentation-only PRs skip the security and test impact reviewers.
3. **Parallel**: The selected reviewers run simultaneously.
4. **Conditional**: If the security reviewer flags a critical issue, a notification or escalation step runs before the aggregator.
5. **Sequential**: The aggregator runs last, combining all available findings into the final review.

This flow minimizes latency (parallel reviewers), avoids waste (conditional skipping), and handles edge cases (escalation).

Architecture types

Multi-agent architectures fall into a few categories based on how coordination happens.

**Centralized orchestrator.** One lead agent controls the entire workflow. It decides which agents to call, in what order, and with what inputs. It collects all outputs and produces the final result. Sub-agents have no direct communication with each other — everything goes through the orchestrator. This is the most common and most predictable architecture.

**Hierarchical.** Multiple levels of coordination. A top-level orchestrator delegates to team leads, and team leads delegate to specialists. This works well for very complex workflows with dozens of agents, but it adds layers of indirection.

**Flat / peer-to-peer.** Agents communicate directly with each other without a central coordinator. The workflow is defined by the connections, not by a controller. Simpler for linear pipelines but harder to manage when you need conditional routing or error handling.

**Blackboard.** Agents share a common workspace where they read and write. Each agent monitors the blackboard and acts when relevant information appears. Powerful for highly dynamic workflows but harder to debug.

Choosing an architecture for the code reviewer

For the code reviewer, we choose a **centralized orchestrator** architecture.

The orchestrator (implemented as the LangGraph workflow) controls the entire pipeline: receives the PR diff, calls the summarizer, decides which reviewers to invoke, dispatches them in parallel, collects outputs, passes everything to the aggregator, and returns the final review.

Why this architecture:

- **Predictability.** The review pipeline has a well-defined structure. We know the steps in advance.
- **Control.** The orchestrator can make conditional decisions (skip reviewers, trigger escalation) from a single point.
- **Simplicity.** Five agents plus one orchestrator is easy to understand, test, and debug.
- **Debuggability.** When something goes wrong, we know exactly where to look: the orchestrator's routing logic, a specific agent's output, or the aggregator's synthesis.

Why other architectures were not chosen:

- **Hierarchical** adds unnecessary complexity for five agents. There is no natural grouping that would benefit from sub-coordinators.
- **Flat/peer-to-peer** would work for the basic case, but we lose the ability to make conditional routing decisions, which requires a central decision point.
- **Blackboard** is overkill for a pipeline workflow. The code reviewer does not need event-driven coordination.

Architecture selection criteria

When choosing an architecture for your own project:

- **Number of agents.** Fewer than 8? Centralized orchestrator. More than 15? Consider hierarchical.
- **Workflow predictability.** Known steps in advance? Centralized. Highly dynamic? Blackboard.
- **Need for conditional logic.** Routing, skipping, escalation? Centralized provides this naturally.
- **Communication complexity.** Agents need to discuss? Peer-to-peer or conversational. Agents report independently? Centralized.
- **Debugging requirements.** Centralized is easiest to debug — one place to inspect full state.

Quiz: Choose the architecture

Consider these three scenarios:

**Scenario 1:** A customer support system with three agents — intent classifier, knowledge base searcher, and response generator — that always run in sequence.

**Scenario 2:** A research assistant with 20+ specialist agents covering different academic domains. A user query is routed to relevant domain experts, who may consult each other.

**Scenario 3:** An automated trading system where market analysis agents, risk assessment agents, and execution agents need to react to real-time data changes without a fixed sequence.

Answers:

Scenario 1: **Flat pipeline** — three agents in a fixed sequence need no complex coordination.

Scenario 2: **Hierarchical** — 20+ agents need sub-coordinators to manage domain clusters.

Scenario 3: **Blackboard** — real-time, event-driven coordination without a fixed sequence.

Practice: Design your communication flow and choose your architecture

Instructions:

1. Draw the execution flow for your project. Mark which steps are sequential, parallel, or conditional.
2. Identify which agents can run in parallel. Verify they truly do not depend on each other's outputs.
3. Define at least one conditional rule: when would you skip an agent or trigger an additional step?
4. State which architecture you are using and write 3-4 sentences justifying why.
5. Write 2-3 sentences explaining why you did not choose at least one alternative architecture.

Expert's example:

My code reviewer uses a mixed communication pattern with a centralized orchestrator architecture. The PR summarizer runs first because the other agents need its output. Then the code quality, test impact, and security reviewers run in parallel because they work independently. If the security reviewer finds a critical issue, the orchestrator triggers a conditional escalation step before producing the final review. For documentation-only PRs, only the quality reviewer runs.

I chose centralized orchestration because five agents do not justify sub-teams (not hierarchical), I need conditional routing (not flat), and my pipeline is predictable (not blackboard).

Reflection

Think about the trade-off between conditional execution and simplicity. Every condition you add is a branch to test and maintain. A simpler system that always runs all reviewers wastes some tokens but is easier to reason about. Also consider: what would change if your project grew to 15 agents? Would your current architecture still work, or would you need to restructure?
