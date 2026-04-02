### Video: Conflict Resolution in the Code Reviewer

| Voice (script) | Screencast (what's happening) | On screen (definitions/diagrams/callouts) |
| ----- | ----- | ----- |
| **Intro**: Multiple reviewers, multiple opinions — sometimes they disagree. In this video, I'll show a real conflict in our code reviewer and implement rules to handle it. | - | Lesson Objective: Handling sub-agent disagreements |
| Let me run the code reviewer on a PR that adds a user deletion endpoint. This PR has both quality and security concerns. | Open a sample diff showing a new endpoint with unvalidated input. | Sample PR: user deletion endpoint |
| Running the workflow... let me show the reviewer outputs side by side. | Run the workflow. Display outputs. | Three reviewer outputs |
| Look at this. The quality reviewer says the function is clean and well-structured. The security reviewer flags unsafe input handling in the same function. Both are correct from their own perspective. | Highlight the contradicting outputs. | Conflict: Quality says "clean" / Security says "unsafe" |
| This is a severity disagreement — the most common type. Quality gave "pass," security gave "fail." What should the overall verdict be? | Show the two verdicts. | Quality: pass / Security: fail |
| Without conflict rules, the aggregator tends to smooth things over — "mostly good, some minor concerns." That's dangerous. It buries a real security issue. | Show a bad aggregator output. | Bad output: buries the security issue |
| Here's my fix. Explicit conflict resolution rules in the aggregator prompt. | Open the aggregator prompt. Add rules. | Conflict rules in the prompt |
| Rule one: security CRITICAL → overall verdict MUST be "request_changes." Security can't be overridden. | Highlight rule 1. | **Rule 1**: Security critical → request_changes |
| Rule two: if security and quality contradict, include BOTH positions. Don't drop either side. | Highlight rule 2. | **Rule 2**: Include both sides |
| I also add programmatic conflict detection. A function that checks: did security fail while quality passed? Do multiple reviewers flag the same files? | Show the `detect_conflicts` function. | Programmatic conflict detection |
| Running again with the rules in place. Now the aggregator explicitly notes the disagreement. The verdict is "request_changes." Action items prioritize the security fix. | Show the improved output. | Improved: conflict surfaced, security prioritized |
| Much better. The review is honest about the trade-off instead of hiding it. | Compare before vs after. | Before vs After |
| **Your turn.** Run your workflow on a conflicting PR. Add conflict rules. Implement programmatic detection. Verify the final review surfaces disagreements. | Show practice instructions. | Practice: Add conflict rules |
