Conflict Resolution

This lesson covers what happens when sub-agents disagree. In a multi-agent system, different specialists can reach contradictory conclusions about the same code — and the system needs a strategy for handling that.

The goal is to implement conflict detection and resolution rules so the code reviewer produces coherent, trustworthy output even when reviewers disagree.

Why conflicts happen

When you have multiple agents analyzing the same code from different perspectives, conflicts are inevitable. Each agent has a different system prompt, a different set of concerns, and a different definition of "good." What the code quality reviewer considers clean, the security reviewer may consider risky.

Conflicts are not bugs — they are a natural consequence of specialization. The problem is not that conflicts exist, but that the system needs a principled way to handle them rather than silently dropping one side.

Types of conflicts in the code reviewer

**Severity disagreements.** The quality reviewer says a function is fine, but the security reviewer flags the same function for unsafe input handling. Both are correct from their own perspective — the code is readable, but it does not sanitize user input.

**Contradictory suggestions.** The quality reviewer suggests simplifying a function by removing a verbose validation block, while the security reviewer insists on keeping it for safety. Following one suggestion breaks the other.

**Verdict conflicts.** The quality reviewer gives "pass," the test reviewer gives "pass," but the security reviewer gives "fail." The overall verdict depends on how you weigh these.

**Scope creep.** A reviewer drifts outside its responsibility and makes a comment that contradicts another reviewer's domain.

Conflict resolution strategies

**Priority-based resolution.** Assign a priority order to review dimensions. Security findings override quality suggestions when they conflict. For the code reviewer:

1. Security findings (highest — safety cannot be overridden)
2. Test impact findings (catching missing tests prevents future problems)
3. Code quality findings (important but not safety-critical)

**Both-sides resolution.** When reviewers conflict, include both positions and let the human decide. The aggregator notes the disagreement explicitly: "The quality reviewer suggests simplifying this function, but the security reviewer recommends keeping the verbose validation for safety."

**Escalation.** When a high-severity conflict is detected, the system flags it for human review instead of producing an automated verdict.

**Arbitration.** A separate arbitrator agent reviews conflicting findings and produces a resolution. This adds latency and cost but can produce better resolutions than simple rules.

Implementing conflict rules in the aggregator

The aggregator is where conflict resolution happens. Add explicit rules to its prompt:

```python
AGGREGATOR_PROMPT = """You are the final aggregator for a code review.
You receive findings from three specialist reviewers: code quality, test impact, and security.

Conflict resolution rules:
1. If the security reviewer flags a CRITICAL issue, the overall verdict MUST be "request_changes" regardless of other reviewers' verdicts.
2. If the security reviewer's finding contradicts a quality reviewer's suggestion (e.g., quality says "simplify" but security says "keep the validation"), include BOTH positions and explain the trade-off. Do not silently drop either side.
3. If two reviewers flag the same code section with different concerns, include both findings — they are complementary, not contradictory.
4. The overall verdict follows this logic:
   - Any CRITICAL security finding → request_changes
   - Any CRITICAL quality or test finding → request_changes
   - Only warnings or info → approve with comments
   - No findings → approve

Your output must be valid JSON with:
- final_review: a structured review document with sections for each dimension
- overall_verdict: approve / request_changes / needs_discussion
- action_items: prioritized list of {priority, description, source_reviewer}
- conflicts: list of any detected disagreements between reviewers, with your resolution"""
```

Without these explicit rules, the LLM tends to smooth over disagreements rather than surfacing them.

Detecting conflicts programmatically

In addition to the aggregator's prompt, you can detect certain conflicts programmatically before the aggregator runs:

```python
def detect_conflicts(state: ReviewState) -> list[dict]:
    conflicts = []

    # Severity override: security critical + quality pass
    if (state.get("security_verdict") == "fail" and
        state.get("quality_verdict") == "pass"):
        conflicts.append({
            "type": "severity_override",
            "description": "Security reviewer failed the PR but quality reviewer passed it.",
            "resolution": "Security takes priority."
        })

    # Overlapping file/line findings from different reviewers
    quality_files = {f["file"] for f in state.get("quality_findings", [])}
    security_files = {f["file"] for f in state.get("security_findings", [])}
    overlap = quality_files & security_files
    if overlap:
        conflicts.append({
            "type": "overlapping_scope",
            "description": f"Both quality and security commented on: {', '.join(overlap)}",
            "resolution": "Include both — they address different concerns on the same code."
        })

    return conflicts
```

These detected conflicts can be added to the state and passed to the aggregator as additional context.

Practice: Add conflict rules

Instructions:

1. Run your workflow on a PR that touches both code quality and security concerns (e.g., a PR that adds a new API endpoint with unvalidated input and some naming issues).
2. Check whether any reviewer outputs contradict each other.
3. Add explicit conflict resolution rules to your aggregator prompt.
4. Implement a basic programmatic conflict detection function.
5. Run the workflow again and verify that the final review surfaces the conflict and applies your resolution rule.

Expert's example:

In one run, the code quality reviewer said the change was clean, but the security reviewer flagged unsafe input handling in the same function.

I added a conflict rule: if the security reviewer raises a high-severity issue, the final aggregator cannot mark the PR as safe without surfacing that warning explicitly. The aggregator now includes both positions: "This function is well-structured and readable (quality reviewer), but it does not validate the user_id parameter before using it in a database query (security reviewer). Address the security concern before merging."

If two reviewer outputs contradict each other, the orchestrator includes both positions in the final review and can optionally escalate to a human reviewer.

Reflection

Conflict resolution is ultimately about trust. When the security reviewer and the quality reviewer disagree, which one should the system trust more? The answer depends on context — a security-critical application should always favor safety, while an internal tool might prioritize developer velocity. How would you adjust the priority order for a different project with different risk tolerances?
