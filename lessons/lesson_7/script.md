### Video: Evaluating Sub-Agent and Pipeline Quality

| Voice (script) | Screencast (what's happening) | On screen (definitions/diagrams/callouts) |
| ----- | ----- | ----- |
| **Intro**: Our code reviewer is running. But is it actually good? In this video, I'll evaluate individual reviewers, compare the multi-agent system against a single-agent baseline, and show you how to measure what matters. | - | Lesson Objective: End-to-end evaluation of the code reviewer |
| First: individual sub-agents. When the final review is weak, we need to know which component is the problem. | Show a weak final review. | Question: Which component failed? |
| Good output has five qualities: specificity, actionability, relevance, calibration, and completeness. | List the five qualities. | Five quality signals |
| **Specificity.** Bad: "The code could be improved." Good: "The function delete_user at line 42 does not validate user_id." | Show bad vs good side by side. | Bad: vague → Good: specific |
| I've created three reference test cases where I know the expected findings. Clean code, obvious issues, and out-of-scope issues. | Show the test cases. | Three reference test cases |
| Running each reviewer on the test cases... The quality reviewer scores well on specificity but drifts into security territory once. The security reviewer has good precision but misses a subtle issue. The test reviewer is the weakest — it says "tests needed" without suggesting which ones. | Show outputs and scores for each reviewer. | Scorecard: Quality (B+), Security (B+), Tests (C) |
| Now let's evaluate the whole pipeline. I built a single-agent baseline that covers all three dimensions in one prompt. One LLM call, one response. | Show the single-agent implementation. | Single-agent baseline |
| Running both systems on the same three test PRs. | Execute both systems. | Side-by-side comparison |
| On the PR with a subtle SQL injection vulnerability — this is where the difference shows. The single agent mentions "be careful with input handling" in passing. The multi-agent security reviewer gives a detailed finding with the specific line. | Show the security finding comparison. | Single agent: vague / Multi-agent: catches it |
| Latency: single agent ~6 seconds, multi-agent ~11 seconds. Token cost: single agent ~3800 tokens, multi-agent ~12500 tokens. About 3x more expensive. | Show timing and token comparisons. | Latency: 6s vs 11s / Tokens: 3800 vs 12500 |
| Is the orchestration worth it? The quality improvement on security findings alone justifies the cost. The multi-agent system catches what the single agent misses. | Show the trade-off summary. | Verdict: Orchestration worth it for security depth |

---

### Video: Optimizing the Code Reviewer

| Voice (script) | Screencast (what's happening) | On screen (definitions/diagrams/callouts) |
| ----- | ----- | ----- |
| **Intro**: We've measured our system's strengths and weaknesses. Now we make it better. One change at a time — observe, diagnose, fix, verify. | - | Video Objective: Iterative optimization |
| **Improvement 1: Security reviewer noise.** It flags too many low-value theoretical concerns. The prompt doesn't distinguish severity levels clearly. | Show the noisy security output. | Problem: Too many low-value findings |
| Fix: explicit severity criteria. CRITICAL for exploitable vulnerabilities. WARNING for risky patterns. And only report critical and warning. | Type the updated prompt. | Updated security prompt with severity levels |
| Before: 7 findings including 4 info-level. After: 3 findings, all critical or warning. The important issues remain — the noise is gone. | Run before and after comparison. | Before: 7 → After: 3 (same critical ones) |
| **Improvement 2: Aggregator context.** It receives the full diff plus all findings, but it only synthesizes findings — it doesn't re-analyze code. Remove the diff. | Show token count before modification. | Problem: Aggregator gets unnecessary context |
| Token savings: aggregator input dropped from ~5000 to ~2000 tokens. Output quality unchanged. | Show the before/after. | 60% token reduction, same quality |
| **Improvement 3: Smarter routing.** Documentation-only PRs don't need security or test reviewers. And "any source change = security relevant" is too broad. | Show a docs-only PR running all reviewers. | Problem: Wasted work on docs-only PRs |
| I update the summarizer to classify security relevance more precisely — auth code, database queries, input parsing. And docs-only PRs only get the quality reviewer. | Modify routing and summarizer prompt. | Smarter routing logic |
| Docs-only PR: before 11 seconds and 12000 tokens. After: 5 seconds and 4000 tokens. | Show the metrics improvement. | Docs PR: 11s → 5s, 12000 → 4000 tokens |
| I also add graceful degradation — if a reviewer times out, the system notes the gap and continues rather than crashing. | Show the safe_review wrapper. | Graceful degradation code |
| Summary across all test cases: quality same or better, latency down 15%, tokens down 30%. Faster, cheaper, less noisy. | Show the comparison table. | Quality ✓ / Latency -15% / Tokens -30% |
| And with that, you've built a complete multi-agent code reviewer — from deciding whether sub-agents were needed, through design, implementation, evaluation, and optimization. | Show the full 7-lesson journey. | Module complete |
| **Your turn.** Evaluate your sub-agents and pipeline. Compare against a baseline. Make three targeted improvements. Document the impact of each change. | Show practice instructions. | Practice: Evaluate and improve |
