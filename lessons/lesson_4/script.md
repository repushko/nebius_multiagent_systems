### Video: Communication Patterns in the Code Reviewer

| Voice (script) | Screencast (what's happening) | On screen (definitions/diagrams/callouts) |
| ----- | ----- | ----- |
| **Intro**: We've defined our roles and boundaries. Now we need to decide how agents talk to each other at runtime and what architecture holds the system together. In this video: communication patterns. | - | Lesson Objective: Designing communication patterns for multi-agent systems |
| There are four patterns: sequential, parallel, hierarchical, and conditional. Most real systems combine several. | Show four pattern diagrams side by side. | Four diagrams: Sequential (A→B→C), Parallel (A→[B,C,D]), Hierarchical (Coordinator→agents), Conditional (if/else routing) |
| **Sequential**: agents run one after another. Simple and easy to debug, but latency is the sum of all agents. | Highlight the sequential diagram. | **Sequential**: Total time = sum of all agents |
| **Parallel**: agents run simultaneously on independent inputs. Latency is the slowest agent, not the sum. This is the biggest performance win. | Highlight the parallel diagram. | **Parallel**: Total time = slowest agent |
| **Conditional**: some agents only run if conditions are met. Saves tokens and reduces noise. | Highlight the conditional diagram. | **Conditional**: Skip irrelevant work |
| Now let me show how these combine in our code reviewer. | Switch to the code editor with graph.py. | |
| Step one: the summarizer runs first. Sequential — the reviewers need the summary. | Show the summarizer node and its edge from START. | Sequential: START → Summarizer |
| Step two: conditional routing. Is this a docs-only PR? Skip security and test reviewers. Source changes? Run all three. | Show the routing function. | Conditional routing logic |
| Step three: selected reviewers run in parallel. In LangGraph, this happens automatically when you add edges from one node to multiple downstream nodes. | Show the three edges from summarizer to reviewers. | Parallel: Summarizer → [Quality, Security, Tests] |
| Let me show the code. The routing function checks flags in the state and returns a list of reviewer nodes to activate. | Type the `add_conditional_edges` call. Walk through the routing function. | Code: routing function + conditional edges |
| Step four: once all reviewers finish, the aggregator runs. Sequential again. | Show the aggregator node and its edge to END. | Sequential: Aggregator → END |
| Latency impact: if each reviewer takes about 5 seconds, sequential would be 15 seconds. Parallel is 5 seconds. Full pipeline: ~3s + 5s + 3s = ~11 seconds instead of ~21. | Show a timing comparison diagram. | Sequential: 21s vs Mixed: ~11s |

---

### Video: System Architecture — Centralized Orchestrator

| Voice (script) | Screencast (what's happening) | On screen (definitions/diagrams/callouts) |
| ----- | ----- | ----- |
| **Intro**: Communication patterns are the micro-level. Now let's zoom out to the macro-level: what architecture organizes the whole system? | - | Video Objective: Selecting a coordination architecture |
| Four main architecture types. Centralized orchestrator: one controller, everything goes through it. Hierarchical: multiple levels of coordination. Flat: agents talk directly. Blackboard: shared workspace, event-driven. | Show four architecture diagrams. | Four architectures side by side |
| For our code reviewer, I'm choosing the centralized orchestrator. Our LangGraph workflow IS the orchestrator. | Show the code reviewer architecture diagram. | Code reviewer: centralized orchestrator |
| It receives the diff, calls the summarizer, decides which reviewers to run, dispatches them in parallel, collects results, passes to the aggregator. One point of control. | Walk through the flow on the diagram. | Flow: Input → Summarizer → [Reviewers] → Aggregator → Output |
| Why centralized? Predictable pipeline, single point for conditional decisions, easy debugging with five agents. | List the reasons. | Reasons: Predictable / Control / Simple / Debuggable |
| Why not the others? Hierarchical — five agents don't need sub-teams. Flat — I need conditional routing. Blackboard — my pipeline isn't event-driven. | Show each alternative with rejection reason. | Why not: Hierarchical / Flat / Blackboard |
| Quick quiz. Three scenarios — pause and think about which architecture fits. | Show the three scenarios. | Quiz: 3 scenarios |
| Scenario 1: three agents in fixed sequence — that's a flat pipeline. Scenario 2: twenty specialist agents — hierarchical. Scenario 3: real-time event-driven trading — blackboard. | Reveal answers one by one. | Answers: Flat / Hierarchical / Blackboard |
| **Your turn.** Draw your execution flow with sequential, parallel, and conditional steps. Choose your architecture and justify it. Explain why you rejected the alternatives. | Show practice instructions. | Practice: Design flow and choose architecture |
