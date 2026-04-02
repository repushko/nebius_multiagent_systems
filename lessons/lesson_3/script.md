### Video: Frameworks Overview and Setup

| Voice (script) | Screencast (what's happening) | On screen (definitions/diagrams/callouts) |
| ----- | ----- | ----- |
| **Intro**: We've designed our code reviewer roles. Now we need to pick the right framework to build it. In this video, I'll survey the major options and explain why I chose LangGraph for this project. | - | Lesson Objective: Choosing and setting up an orchestration framework |
| First — why use a framework at all? You could wire agents together with raw API calls. But as you add parallel execution, state management, conditional routing, and error recovery, you end up reimplementing what frameworks already provide. | Show a simple Python script with manual API calls. | **Definition**: **Orchestration framework** = library that manages agent coordination, state, and execution flow |
| Let's look at the major options. Starting with LangGraph. | Show LangGraph documentation page. | **LangGraph** — part of the LangChain ecosystem |
| LangGraph models workflows as directed graphs. Each node is a processing step — an agent call, a tool invocation, a decision. Edges define how data flows. State is first-class: each graph has a typed state object that nodes read and write. | Show a simple LangGraph example diagram. | Diagram: nodes connected by edges, with a state object flowing through |
| For our code reviewer, the graph maps directly to our roles. Summarizer node, three parallel reviewer nodes, aggregator node. That's why I chose it. | Draw the code reviewer graph. | Graph: Summarizer → [Quality, Security, Tests] → Aggregator |
| Next: CrewAI. It takes a role-based approach — you define agents with roles, goals, and backstories, then organize them into a crew. It's intuitive and great for prototyping, but gives you less control over execution flow. | Show CrewAI documentation briefly. | **CrewAI** — role-based, higher-level abstraction |
| Autogen by Microsoft focuses on multi-agent conversations — agents as participants in a group chat. Great for tasks that need discussion, but not ideal for our pipeline-style code reviewer. | Show Autogen documentation briefly. | **Autogen** — conversational multi-agent model |
| OpenAI Agents SDK provides clean primitives for tool use, handoffs, and guardrails. Tight OpenAI integration but less flexible if you want other model providers. | Show OpenAI Agents SDK documentation briefly. | **OpenAI Agents SDK** — integrated with OpenAI ecosystem |
| Other frameworks worth knowing: Semantic Kernel for enterprise Azure integration, Haystack for document-heavy workflows, DSPy for optimization-focused approaches. The landscape moves fast. | Show logos or names briefly. | Others: Semantic Kernel / Haystack / DSPy |
| For our code reviewer, I'm going with LangGraph. Three reasons. | Switch to editor. | |
| One: the pipeline maps to a graph. Summarizer, parallel reviewers, aggregator — that's a directed graph with clear edges. | Show the graph structure. | Reason 1: Clear graph structure |
| Two: shared state. The diff, the summary, reviewer outputs — LangGraph's typed state handles this cleanly. | Show the ReviewState TypedDict. | Reason 2: Typed state management |
| Three: conditional routing. We'll want to skip the security reviewer for doc-only PRs, or escalate critical findings. Conditional edges make this explicit. | Show a conditional edge example. | Reason 3: Conditional routing support |
| Let's set it up. First, install the packages. | Open terminal. Run `pip install langgraph langchain-core langchain-anthropic`. | Terminal: pip install command |
| Now let's create the skeleton graph. I'll define the state first — a TypedDict with fields for each piece of data that flows through the pipeline. | Create `graph.py`. Type the ReviewState class. | Highlight: `class ReviewState(TypedDict)` |
| Then I create a StateGraph with that state type, add placeholder nodes for each role, and wire the edges. | Type the graph setup code. | Graph code with nodes and edges |
| Summarizer connects to all three reviewers. Each reviewer connects to the aggregator. Aggregator connects to END. | Point to the edge definitions. | Arrow diagram matching the code |
| Let me compile and verify it works. | Run the script, show no errors. | Terminal: successful execution |
| That's our skeleton. In the next lessons, we'll design the communication patterns and implement the actual agent logic. | Show the final code. | Final card: LangGraph skeleton ready |
