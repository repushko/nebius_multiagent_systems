### Video: Role Decomposition for the Code Reviewer

| Voice (script) | Screencast (what's happening) | On screen (definitions/diagrams/callouts) |
| ----- | ----- | ----- |
| **Intro**: We've chosen to build an automated code reviewer. Now the question is: what should each sub-agent do? In this video, we'll break the code review workflow into specialized roles with clear inputs and outputs. | - | Lesson Objective: Decomposing the code reviewer into sub-agent roles |
| Let's start with the end goal. What does a good code review produce? A structured document with comments on quality, security concerns, test coverage gaps, and an overall summary. | Write the end goal on screen. | **End goal**: Structured code review document |
| Each of these components requires different expertise. A quality comment looks at readability and conventions. A security finding looks for injection risks and hardcoded secrets. These are different skills — and that's what makes this a good decomposition target. | Draw arrows from components to expertise types. | Diagram: quality ← senior dev / security ← security engineer / tests ← QA engineer |
| Here's the principle: each agent should have one clear job. If you can't describe what it does in one sentence, the role is too broad. | Show the principle on screen. | **Principle**: One agent = one clear job |
| **Role 1: PR Summarizer.** Reads the raw diff and explains what changed. Input: the diff. Output: a structured summary — which files changed, what the intent appears to be. This gives the other agents shared context. | Write role 1 on the role list. | **PR Summarizer**: diff → structured summary |
| **Role 2: Code Quality Reviewer.** Checks readability, maintainability, naming, code smells. Input: the diff plus the summary. Output: specific code-level comments. | Write role 2. | **Code Quality Reviewer**: diff + summary → quality comments |
| **Role 3: Test Impact Reviewer.** Checks whether new or updated tests are needed. Input: the diff, the summary, and existing test files. Output: test coverage assessment. | Write role 3. | **Test Impact Reviewer**: diff + summary + tests → test assessment |
| **Role 4: Security Reviewer.** Looks for unsafe input handling, hardcoded secrets, injection risks, permission issues. Input: the diff plus the summary. Output: security findings. | Write role 4. | **Security Reviewer**: diff + summary → security findings |
| **Role 5: Final Aggregator.** Combines all findings into one coherent review. Without this, the developer gets four disconnected outputs. Input: summary plus all reviewer outputs. Output: unified review with a verdict. | Write role 5. | **Final Aggregator**: summary + all reviews → unified review |
| Notice the dependency structure. The summarizer runs first — everyone else needs its output. Then roles 2, 3, and 4 are independent of each other — they can run in parallel. Finally, the aggregator needs all of them. | Draw the dependency diagram. | Dependency diagram: Summarizer → [Quality, Tests, Security] → Aggregator |
| Common mistakes to avoid. Too many roles — more than 6-7 and some are too narrow. Circular dependencies — if A needs B and B needs A, restructure. Roles defined by tool instead of concern — "the GitHub API agent" is not a role. And don't skip the aggregator. | Show each mistake with examples. | Mistakes: Too many roles ✗ / Circular deps ✗ / Tool-based roles ✗ / No aggregator ✗ |

---

### Video: Responsibility Boundaries and Handoffs

| Voice (script) | Screencast (what's happening) | On screen (definitions/diagrams/callouts) |
| ----- | ----- | ----- |
| **Intro**: We have five roles. But having roles isn't enough — we need to define exactly what each agent owns, what it ignores, and how data flows between them. | - | Video Objective: Defining responsibility boundaries and information flow |
| Why do boundaries matter? Three problems happen without them. Duplication: two agents flag the same issue. Gaps: each agent assumes the other covers something. Interference: one agent's suggestion contradicts another's. | Show three problem cards. | **Duplication** / **Gaps** / **Interference** |
| The fix is a responsibility matrix. Each concern has exactly one owner. Let me build one for the code reviewer. | Open a table view. | Responsibility matrix header |
| Code readability, naming, code smells — quality reviewer. Test coverage gaps, missing tests — test reviewer. Injection risks, secrets, permissions — security reviewer. Summary — summarizer. Synthesis and verdict — aggregator. | Fill in the matrix column by column. | Complete responsibility matrix |
| The key rule: if a concern is in one agent's checklist, it must NOT be in another's. One owner per concern. | Highlight the rule. | **Rule**: One owner per concern |
| Now let's define the handoff formats. Each reviewer outputs a consistent JSON format: file path, line range, severity, description, suggestion. Plus an overall verdict. | Show an example JSON output. | Consistent reviewer output format |
| Using a consistent format makes the aggregator's job straightforward — it reads arrays of issues from all reviewers and combines them. No format translation needed. | Show the aggregator reading three consistent outputs. | Aggregator combining three JSON arrays |
| Finally, enforce boundaries in the system prompt. Each agent's prompt explicitly states what it does NOT cover. This prevents drift. | Show a system prompt with exclusion list. | Example: "You do NOT evaluate: security, test coverage..." |
| Without the exclusion list, agents tend to wander into each other's territory — especially on gray-area issues. The exclusion list makes the boundary explicit and enforceable. | Highlight the exclusion section. | Callout: Explicit exclusions prevent drift |
| **Your turn.** Build your responsibility matrix. Define handoff formats. Write exclusion lists for each agent's prompt. | Show practice instructions. | Practice: Design your roles and boundaries |
