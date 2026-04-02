Do You Even Need Sub-Agents?

This lesson helps you decide whether a task genuinely benefits from multiple specialized agents or whether a single agent would do the job. Not every problem needs orchestration, and choosing the wrong approach wastes time and adds complexity without value.

The goal is to develop a practical sense for when sub-agents are worth the overhead — and to choose a suitable task for your module project.

Why this question matters

When you first learn about multi-agent systems, it is tempting to split every problem into sub-agents. But orchestration has real costs: more prompts to maintain, more failure points, higher latency, and higher token usage. A single well-designed agent with good tools can handle many tasks that seem complex at first glance.

The right question is not "Can I use sub-agents here?" but "Do sub-agents actually improve the outcome?"

Sub-agents earn their place when a task has multiple distinct concerns that benefit from specialized prompts, when the combined context would overflow a single agent's window, or when parts of the workflow can run in parallel for speed.

Signs that a single agent is enough

Some tasks look complex but are actually linear: one agent reads some input, reasons about it, and produces output. Here are clues that you do not need sub-agents:

- The task has one clear objective with one type of expertise required.
- All the information fits comfortably in one context window.
- There are no independent subtasks that could run in parallel.
- The output is a single artifact (a summary, a test file, a translation).

For example, explaining an unfamiliar function in a codebase is a single-agent task. The agent reads the function, considers its context, and writes an explanation. There is no benefit in having a "code reader agent" pass results to an "explanation writer agent" — it just adds latency and loses context.

Similarly, generating unit tests for one module is typically a single-agent task. The agent reads the module, understands the interfaces, and writes tests. The reasoning is contained, and splitting it would fragment the context the agent needs.

Signs that sub-agents add value

Other tasks involve multiple independent concerns, each requiring different expertise or context. Here are clues that sub-agents are worth considering:

- The task requires multiple distinct types of analysis (security, performance, style).
- Different parts of the workflow can run independently and in parallel.
- The combined context from all subtasks would overwhelm a single prompt.
- The task involves routing, triage, or delegation — deciding which specialist should handle what.
- Different subtasks benefit from different system prompts, tools, or output formats.

Code review is a textbook example. When a developer opens a pull request, a thorough review covers code quality, security, test coverage, and a high-level summary — each of these is a distinct concern requiring different expertise. A single "review everything" prompt tends to produce shallow, generic feedback. Specialized agents for each dimension produce deeper, more actionable output — and they can run in parallel.

Tasks that are not good candidates at all

Some tasks seem automatable but are too unreliable or too risky for an agentic system at this stage:

- Automatically fixing a flaky production bug requires deep understanding of system behavior, side effects, and deployment context. The risk of making things worse is high, and the feedback loop is slow.
- Tasks that require real-time human judgment at every step (like live incident response) do not benefit from autonomous orchestration.
- Tasks where the cost of a wrong answer is very high and verification is difficult.

These are not tasks you should avoid forever — but they are poor choices for a learning project where you want clear, measurable results.

A decision framework

When evaluating a task, ask yourself these questions in order:

1. Can a single agent with the right tools solve this in one pass? If yes, use a single agent.
2. Does the task involve multiple independent concerns? If yes, sub-agents may help.
3. Can subtasks run in parallel? If yes, sub-agents can reduce latency.
4. Would splitting the task let you tune each part independently? If yes, sub-agents improve quality.
5. Is the orchestration overhead justified by the improvement? If the task is small or infrequent, the overhead may not be worth it.

The project options

For this module, we will build an automated code reviewer as the main project — a system that reviews pull requests across multiple dimensions using specialized sub-agents. This is a strong multi-agent candidate because each review dimension (code quality, security, test impact) requires different expertise and can run independently.

If you prefer a different domain, two alternative projects are available:

**Contract reviewer** — analyzes a legal contract for compliance, risk clauses, missing terms, and plain-language summary. Each analysis type requires different expertise and can run independently.

**Career planner** — generates a professional development plan by assessing current skills, identifying gaps, researching opportunities, and creating a timeline. Each phase is a distinct task with different inputs and outputs.

All three projects follow the same orchestration principles. The lessons will use the code reviewer as the running example, but you can apply every concept to whichever project you choose.

Practice: Choose your project task

You have seen how to evaluate whether a task benefits from sub-agents. Now, apply this framework to confirm your project choice.

Instructions:

1. Consider the code reviewer task: reviewing a pull request across multiple dimensions (code quality, security, test coverage, summary). Apply the five decision-framework questions above. Does each question point toward sub-agents?
2. If you prefer one of the alternative projects, apply the same framework to your chosen task and write down your answers.
3. Write 2-3 sentences explaining why your chosen task benefits from sub-agents rather than a single-agent design.

Expert's example:

I considered five tasks:

1. Explain an unfamiliar function in the codebase
2. Generate unit tests for one module
3. Automatically fix a flaky production bug
4. Triage incoming bug reports and route them
5. Review a pull request across several dimensions

Tasks 1 and 2 can be solved with one agent. There is little value in sub-agents here because the reasoning is self-contained — the agent reads one piece of code and produces one output. Splitting the work would fragment the context the agent needs without adding specialization.

Task 3 cannot be automated reliably enough for this project because fixing production bugs requires understanding runtime behavior, deployment context, and potential side effects. The feedback loop is too slow and the risk too high for a learning project.

Tasks 4 and 5 are good candidates for orchestration because they involve multiple independent concerns. Bug triage requires classification, prioritization, and routing — each a distinct subtask. Code review benefits from specialized reviewers for code quality, security, and test coverage that can run in parallel.

I am choosing task 5, code review, because it has clear, distinct sub-agent roles, the outputs are well-defined, and I can measure quality by comparing sub-agent reviews against what a human reviewer would catch.

Reflection

Think about a task you recently completed that felt like it had too many moving parts for one prompt. Could you have split it into focused subtasks, each handled by a specialized agent? What would you have gained — and what coordination overhead would you have introduced? The tension between specialization and coordination cost is central to multi-agent design, and developing intuition for this trade-off will serve you throughout the module.
