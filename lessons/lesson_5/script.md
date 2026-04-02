### Video: Designing State for the Code Reviewer

| Voice (script) | Screencast (what's happening) | On screen (definitions/diagrams/callouts) |
| ----- | ----- | ----- |
| **Intro**: We've designed the architecture and communication patterns. Now we implement. In this video, we'll define the shared state and set up the data flow for our code reviewer. | - | Lesson Objective: Designing state for multi-agent workflows |
| State is the shared memory of your workflow. Each agent reads from it and writes to it. Get it right, and agents have exactly the context they need. Get it wrong, and you get shallow results or wasted tokens. | Show a state object diagram. | **Definition**: **State** = shared data that flows through the workflow |
| In LangGraph, state is a TypedDict. Let me build the one for our code reviewer. | Open editor. Create a new file. | |
| First: the inputs. The diff — the raw PR content — and PR metadata like title, author, description. | Type the input fields. | `diff: str` / `pr_metadata: dict` |
| Next: the summarizer's output. A structured summary, the list of changed files, and two routing flags — does this PR have source changes? Security-relevant changes? | Type the summarizer output fields. | `summary: str` / `changed_files: list` / routing flags |
| Then: each reviewer's output. Findings as a list of issues, plus a verdict. Three reviewers, three pairs of fields. | Type the reviewer output fields. | Three pairs: findings + verdict |
| Finally: the aggregator's output. Final review document, overall verdict, prioritized action items. | Type the aggregator output fields. | `final_review` / `overall_verdict` / `action_items` |
| Key rule: each field has exactly one owner — the agent that writes to it. No two agents write to the same field. | Highlight the ownership. | **Rule**: One writer per field |
| Each agent reads only what it needs. The quality reviewer reads diff and summary, writes quality findings and verdict. It never sees security findings. | Show read/write diagrams for each agent. | Read/write scope per agent |
| One important consideration: the diff can be huge. If it exceeds 8000 tokens, we'll have the summarizer process everything but give reviewers the summary plus targeted file excerpts. | Show the threshold strategy. | Token threshold: 8000 |

---

### Video: Assembling and Running the Code Reviewer

| Voice (script) | Screencast (what's happening) | On screen (definitions/diagrams/callouts) |
| ----- | ----- | ----- |
| **Intro**: State is defined. Now let's implement the agent functions, wire the graph, and run it end to end on a real PR diff. | - | Video Objective: Building and running the complete workflow |
| Every agent follows the same pattern: read from state, construct a prompt, call the LLM, parse the JSON response, return state updates. | Show the pattern template. | Pattern: read state → prompt → LLM → parse → return updates |
| Let me implement the summarizer. The system prompt tells it to produce structured JSON with a summary, changed files, and routing flags. | Type the summarizer function and prompt. | Summarizer implementation |
| Notice the prompt focuses on intent: "Added a user deletion endpoint" is better than "added 3 functions." | Point to the prompt guidance. | Callout: Focus on intent |
| Now the quality reviewer. Same pattern — different prompt. The prompt explicitly says: you do NOT evaluate security or test coverage. | Type the quality reviewer. Highlight the exclusion list. | Quality reviewer with exclusions |
| Test and security reviewers follow the same pattern. Different prompts, same output format — findings as JSON with file, line range, severity, description, suggestion. | Show all reviewer implementations briefly. | Consistent output format across reviewers |
| Time to wire the graph. StateGraph, add each function as a node, define edges with conditional routing. | Type the graph setup code. | Graph definition |
| The routing function checks the summarizer's flags and decides which reviewers to run. Quality always runs. Test and security are conditional. | Type the routing function. | Routing logic |
| Let me compile and run it on a sample diff — this PR adds a user deletion endpoint with authentication code. | Open a sample diff. Execute `asyncio.run(review_pr(diff))`. | Terminal: Running... |
| The summarizer runs first. Here's its output — a structured summary with routing flags. Both flags true, so all three reviewers will run. | Show the summarizer output. | Summarizer output: summary + flags |
| Now the three reviewers run in parallel. Watch — they start at the same time. | Show parallel execution in logs. | Parallel: 3 reviewers simultaneously |
| Quality found a naming issue and a long function. Tests notes missing test cases. Security flagged unvalidated input. Each output follows the same JSON format. | Show each reviewer's output. | Three reviewer outputs |
| The aggregator combines everything into one review. Sections for each dimension, overall verdict "request changes," prioritized action items. | Show the final review. | Final review: structured, actionable |
| Total time: about 11 seconds. Five agents, shared state, parallel execution, conditional routing. A working multi-agent code reviewer. | Show timing and final output. | Complete pipeline: ~11 seconds |
| **Your turn.** Define your state, implement your agents, wire the graph, run it on a real diff. Inspect every stage of the output. | Show practice instructions. | Practice: Build your first version |
