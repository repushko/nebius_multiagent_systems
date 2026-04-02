Role Decomposition and Responsibility Boundaries

This lesson covers how to break a complex workflow into specialized sub-agent roles and define clear boundaries between them. You have decided that the code reviewer task benefits from multiple agents. Now you need to decide what each agent does, what it receives as input, what it produces as output — and critically, what it must not do.

The goal is to design a complete role map with defined responsibilities, inputs, outputs, dependencies, and explicit boundaries for your project.

Why decomposition and boundaries go together

Designing roles without boundaries leads to agents that overlap, duplicate work, or drift into each other's territory. Designing boundaries without well-defined roles leads to artificial constraints on agents that do not have clear jobs yet. The two must be done together.

A well-decomposed system has agents that are easy to prompt, easy to test, and easy to replace. You should be able to describe each agent's job in one sentence. If you cannot, the role is probably too broad or too vague.

Principles of role design

When splitting a workflow into roles, follow these principles:

**Single responsibility.** Each agent should have one clear job. "Review code quality" is a clear job. "Review code quality and also check for security issues and summarize what changed" is three jobs crammed into one role.

**Clear inputs and outputs.** For each role, define exactly what the agent receives and what it returns. If you cannot specify the input and output format, the role is not well-defined yet.

**Independence where possible.** Roles that do not depend on each other's outputs can run in parallel. Design for independence when you can — it reduces latency and simplifies coordination.

**Distinct expertise.** Each role should require a different system prompt or toolset. If two roles would have nearly identical prompts, they are probably the same role.

**Composability.** The outputs of one role should be usable as inputs to another without manual transformation. Design output formats that downstream agents can consume directly.

How to find the roles

Start with the end goal and work backwards. For the code reviewer, the final output is a structured review with comments on code quality, security concerns, test coverage gaps, and an overall summary. Each of these is a distinct piece of analysis — and each one maps to a role.

Another approach is to think about the experts you would assemble if you were doing this task with a team of humans. A code review might involve a senior developer (code quality), a security engineer (security), a QA engineer (test impact), and a tech lead (final summary). Each human expert maps to an agent role.

A third approach is to look at the workflow steps. What happens first, second, third? Steps that require different context or different expertise are candidates for separate roles.

Decomposition for the code reviewer

For the code reviewer, we break the workflow into five roles:

**1. PR Summarizer**
- Input: the raw diff (added, modified, and deleted lines)
- Output: a structured summary — what changed, which files were affected, what the intent of the change appears to be
- Why this role exists: the other reviewers need to understand the change before they can evaluate it. The summarizer provides shared context.

**2. Code Quality Reviewer**
- Input: the diff and the PR summary
- Output: comments on readability, maintainability, naming, code smells, and adherence to project conventions
- Why this role exists: code quality is a distinct concern from security or testing. A focused prompt produces more specific, actionable feedback than a generic "review everything" prompt.

**3. Test Impact Reviewer**
- Input: the diff, the PR summary, and optionally the existing test files
- Output: assessment of whether new or updated tests are needed, and which test cases should be added
- Why this role exists: test coverage analysis requires understanding both the change and the existing test suite. A dedicated role can focus on coverage gaps without being distracted by style issues.

**4. Security Reviewer**
- Input: the diff and the PR summary
- Output: security concerns — unsafe input handling, hardcoded secrets, injection risks, permission issues
- Why this role exists: security review requires a different mindset and checklist from code quality. A focused security prompt catches issues that a generalist reviewer might miss.

**5. Final Aggregator**
- Input: the PR summary and all reviewer outputs
- Output: a unified review document with sections for each concern, an overall verdict, and prioritized action items
- Why this role exists: without aggregation, the developer receives four separate outputs and has to synthesize them. The aggregator creates a coherent, actionable review.

Decomposition for alternative projects

If you chose the contract reviewer:

1. **Contract Parser** — extracts key terms, dates, parties, and clause structure from the raw document.
2. **Compliance Checker** — evaluates whether the contract meets regulatory and company policy requirements.
3. **Risk Analyst** — identifies unfavorable clauses, liability exposure, and missing protections.
4. **Plain Language Summarizer** — rewrites the key terms in accessible language for non-legal stakeholders.
5. **Final Aggregator** — combines all analyses into a structured report with a recommendation.

If you chose the career planner:

1. **Skills Assessor** — evaluates the user's current skills based on their resume, self-assessment, or project history.
2. **Gap Analyst** — compares current skills against target role requirements and identifies gaps.
3. **Opportunity Researcher** — finds relevant courses, certifications, projects, or roles that address the identified gaps.
4. **Timeline Builder** — creates a realistic development plan with milestones and deadlines.
5. **Plan Synthesizer** — combines all outputs into a cohesive professional development plan.

Responsibility matrix

Once you have roles, you need to ensure each concern has exactly one owner. A responsibility matrix maps concerns to agents. For each concern, exactly one agent is the owner. Others may be informed, but they do not produce output on that concern.

| Concern | PR Summarizer | Quality Reviewer | Test Reviewer | Security Reviewer | Aggregator |
|---|---|---|---|---|---|
| What changed (files, intent) | **Owner** | - | - | - | - |
| Code readability and naming | - | **Owner** | - | - | - |
| Code smells and duplication | - | **Owner** | - | - | - |
| Project convention adherence | - | **Owner** | - | - | - |
| Test coverage gaps | - | - | **Owner** | - | - |
| Missing test cases | - | - | **Owner** | - | - |
| Test quality assessment | - | - | **Owner** | - | - |
| Injection and input handling | - | - | - | **Owner** | - |
| Secrets and credentials | - | - | - | **Owner** | - |
| Permission and access issues | - | - | - | **Owner** | - |
| Dependency vulnerabilities | - | - | - | **Owner** | - |
| Synthesizing all findings | - | - | - | - | **Owner** |
| Overall verdict | - | - | - | - | **Owner** |
| Prioritizing action items | - | - | - | - | **Owner** |

The key rule: if a concern appears in the code quality reviewer's checklist, it must not appear in the security reviewer's checklist (and vice versa). Each concern has exactly one owner.

Dependency graph

Dependencies determine execution order. An agent cannot start until its required inputs are available.

```
START → PR Summarizer → Code Quality Reviewer  ─┐
                      → Test Impact Reviewer   ─┤→ Final Aggregator → END
                      → Security Reviewer      ─┘
```

The PR Summarizer has no dependencies — it works directly from the raw diff. The three specialist reviewers depend on the summarizer's output but not on each other. The aggregator depends on all three reviewers and the summary.

This gives us one sequential step (summarizer), one parallel step (three reviewers), and one sequential step (aggregator). The total latency is the summarizer's time plus the slowest reviewer's time plus the aggregator's time — not the sum of all five agents.

Information flow and handoff design

Each handoff should specify what data moves and in what format.

**START → PR Summarizer:**
The summarizer receives the raw PR diff and metadata: title, description, author, target branch.

**PR Summarizer → Specialist Reviewers:**
The summarizer produces a structured summary including: a list of changed files with change types, a high-level description of the change intent, and key patterns detected (new API endpoint, refactored function, configuration change). Each specialist reviewer receives the original diff plus this summary.

**Specialist Reviewers → Final Aggregator:**
Each reviewer produces findings in a consistent format: a list of issues, each with file path, line range, severity (critical/warning/info), description, and suggestion, plus an overall assessment for that dimension (pass/concerns/fail). Consistent output format across all reviewers makes aggregation straightforward.

**Final Aggregator → END:**
The aggregator combines all findings into one review document with the PR summary, a section for each review dimension, a prioritized list of action items, and an overall verdict (approve / request changes / needs discussion).

Boundary enforcement in prompts

Responsibility boundaries are enforced through system prompts. Each agent's prompt should explicitly state what it does and does not cover:

```
You are a code quality reviewer. Your job is to evaluate readability,
maintainability, naming, and adherence to project conventions.

You do NOT evaluate:
- Security concerns (handled by the security reviewer)
- Test coverage (handled by the test impact reviewer)
- What the change does at a high level (already covered by the summary)

Focus on concrete, actionable comments tied to specific lines of code.
```

This explicit exclusion list prevents the agent from drifting into another agent's territory.

Common decomposition mistakes

**Too many roles.** If you have more than 6-7 roles for a single workflow, some are probably too narrow. Look for roles that could be merged without losing specialization.

**Roles that depend on each other circularly.** If Agent A needs output from Agent B and Agent B needs output from Agent A, your decomposition has a circular dependency. Restructure so that information flows in one direction.

**Roles defined by tool rather than by concern.** "The agent that calls the GitHub API" is not a role — it is an implementation detail. Define roles by what they analyze or decide, not by which tool they happen to use.

**Skipping the aggregator.** Without an aggregator, the system produces multiple disconnected outputs. Someone has to synthesize them — if it is not an agent, it is the user. An aggregator role is almost always worth including.

Practice: Design your roles and boundaries

Instructions:

1. Write down the final output your system should produce. For the code reviewer, this is a structured review document.
2. List the distinct types of analysis needed and define a role for each with: a name, a one-sentence description, the input it receives, and the output it produces.
3. Create a responsibility matrix. Mark exactly one owner for each concern.
4. Draw the dependency graph. Which agents can run in parallel?
5. For each handoff, specify the data format — what fields the output contains.
6. Write one sentence for each agent describing what it explicitly does not do.

Reflection

Look at your role list and responsibility matrix together. Could any two roles be merged without losing quality? Could any role be split further? The right granularity depends on your specific task. Also consider what happens when a concern falls in a gray area — like a function that is both hard to read and has a subtle security implication. Clear boundaries mean you have to decide in advance which agent owns it.
