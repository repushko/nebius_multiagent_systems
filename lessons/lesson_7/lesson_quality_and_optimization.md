Quality Control and Optimization

This lesson covers the full evaluation and improvement cycle: assessing individual sub-agent outputs, evaluating the whole pipeline against a baseline, and making targeted optimizations. You have a working code reviewer — now you make it good.

The goal is to measure your system's quality, latency, and cost, then iteratively improve it based on what you find.

Part 1: Evaluating individual sub-agents

Before you can assess the whole system, you need to know whether each specialist reviewer is doing its job well. When the final review is weak, you need to know why: is the aggregator dropping good inputs, or is a reviewer producing shallow output?

What good output looks like

Each reviewer should meet different criteria, but some quality signals are universal:

**Specificity.** Good findings reference specific files, line ranges, and code patterns. "The function `delete_user` at line 42 does not validate the `user_id` parameter before using it in the SQL query" — not "The code could be improved."

**Actionability.** Each finding should suggest what to do. "Add input validation using the existing `validate_id()` utility" — not "Be careful with input handling."

**Relevance.** Findings should match the reviewer's domain. The quality reviewer should not produce security findings.

**Calibration.** Severity levels should be meaningful. A naming inconsistency is "info," a missing null check is "warning," an SQL injection vector is "critical."

**Completeness.** The reviewer should catch the issues that exist, not just a subset.

Quality criteria per reviewer

**PR Summarizer:** Does the summary capture intent? Are routing flags set correctly?

**Code Quality Reviewer:** Are comments tied to specific lines? Does it avoid security or test territory? Are suggestions implementable?

**Test Impact Reviewer:** Does it suggest specific test cases, not just "add more tests"? Does it distinguish new tests from updates to existing tests?

**Security Reviewer:** Does it flag real risks with specific code patterns? Does it correctly categorize severity?

Evaluating with reference examples

Create 3-5 reference PR diffs where you know the expected findings:

1. **Clean code, no issues.** Reviewers should produce few findings and a "pass" verdict.
2. **Obvious issues in the reviewer's domain.** The quality reviewer should catch naming problems; the security reviewer should catch an SQL injection risk.
3. **Issues outside the reviewer's domain.** Include a security issue and verify the quality reviewer does NOT flag it (boundary check).
4. **Mixed severity.** Include critical and minor issues; verify correct severity calibration.

```python
async def evaluate_reviewer(reviewer_fn, test_cases):
    results = []
    for case in test_cases:
        state = {"diff": case["diff"], "summary": case["summary"]}
        output = await reviewer_fn(state)
        results.append({
            "test_case": case["name"],
            "expected_findings": case["expected_findings"],
            "actual_findings": output.get("findings", []),
            "expected_verdict": case["expected_verdict"],
            "actual_verdict": output.get("verdict", ""),
        })
    return results
```

Score each reviewer on:
- **Recall:** How many expected findings did it catch?
- **Precision:** How many of its findings were relevant?
- **Boundary adherence:** Did it stay within its domain?
- **Severity calibration:** Did it assign correct severity levels?

Part 2: Evaluating the whole pipeline

Individual sub-agent evaluation tells you whether each component works. But the whole system can fail in ways that individual evaluations miss: the aggregator drops findings, conditional routing skips a reviewer it should not, or the coordination overhead is not worth the quality improvement.

Establishing a single-agent baseline

Build a single-agent code reviewer for comparison:

```python
SINGLE_AGENT_PROMPT = """You are a code reviewer. Given a PR diff, produce a thorough review covering:
1. Code quality: readability, maintainability, naming, code smells
2. Test impact: whether new or updated tests are needed
3. Security: unsafe input handling, hardcoded secrets, injection risks

Your output must be valid JSON with:
- review: a structured review with sections for quality, tests, and security
- verdict: approve / request_changes / needs_discussion
- action_items: prioritized list of {priority, description}"""

async def single_agent_review(diff: str, metadata: dict) -> dict:
    response = await llm.ainvoke([
        SystemMessage(content=SINGLE_AGENT_PROMPT),
        HumanMessage(content=f"PR: {metadata.get('title', '')}\n\nDiff:\n{diff}")
    ])
    return json.loads(response.content)
```

Quality comparison

Run both systems on the same reference PRs. Compare:

- **Coverage.** Does the multi-agent system find issues the single agent misses? Specialized prompts often catch domain-specific issues that a generalist overlooks — especially in security.
- **Depth.** Are multi-agent findings more detailed and actionable?
- **Consistency.** Does the multi-agent system produce structured, predictable output?
- **Accuracy.** False positives or false negatives unique to either approach?

Latency comparison

- Single agent: 1 LLM call, ~5-8 seconds
- Multi-agent: 3 sequential steps (summarizer ~3s, slowest reviewer ~5s, aggregator ~3s) = ~11 seconds

The multi-agent system is slower, but not 5x slower — parallelism helps.

Cost comparison

- Single agent: ~2000-4000 input tokens, ~500-1000 output tokens
- Multi-agent: ~8000-12000 total input tokens, ~2000-3000 total output tokens

The multi-agent system uses roughly 3-4x more tokens. This is the primary cost of orchestration.

Making the trade-off decision

- Does the multi-agent system catch issues the single agent misses? If yes, the quality improvement justifies the overhead.
- Is the latency acceptable? For CI pipelines, 11 seconds is fine. For interactive use, consider simplifying.
- Is the token cost acceptable? At current prices, the per-review cost difference is small. At thousands of reviews per day, it adds up.

Part 3: Optimization

You have evaluation data. Now make targeted improvements.

The optimization loop

1. **Observe.** Run on test cases, note specific problems.
2. **Diagnose.** Is it a prompt issue, routing issue, state issue, or architecture issue?
3. **Fix.** Make one targeted change.
4. **Verify.** Re-run test cases, confirm the fix worked without regressions.

Resist the urge to change multiple things at once. One change, measure, repeat.

Prompt revision

**Problem: Security reviewer flags low-value issues.**

Fix: Add explicit severity criteria:

```python
SECURITY_PROMPT_V2 = """You are a security reviewer for code changes.

Rate issues by severity:
- CRITICAL: Exploitable vulnerabilities (SQL injection, RCE, auth bypass, hardcoded secrets). Must be fixed before merging.
- WARNING: Risky patterns that could become vulnerabilities (missing input validation, overly permissive CORS). Should be addressed.
- INFO: Minor security hygiene suggestions.

Only report CRITICAL and WARNING issues. Do not report INFO unless no higher-severity findings exist.

You do NOT evaluate code quality, naming, or test coverage."""
```

**Problem: Test reviewer says "add tests" without specifics.**

Fix: Require concrete test cases in the output:

```python
TEST_PROMPT_V2 = """You are a test impact reviewer.

For each file that needs tests, provide:
1. The specific function or behavior that needs testing
2. At least two concrete test cases (describe input and expected output)
3. Whether this is a new test or an update to an existing test

Do NOT evaluate code quality or security concerns."""
```

Reducing unnecessary context

**Problem: Aggregator receives the full diff.**

The aggregator synthesizes findings — it does not re-analyze code. Remove the diff from its input. This can cut the aggregator's input tokens by 40-60%.

Smarter routing

**Problem: Security reviewer runs on every PR with source changes.**

Make the summarizer classify security relevance more precisely:

```python
# In the summarizer prompt:
"""For has_security_relevant_changes, set to true ONLY if the diff touches:
- Authentication or authorization code
- Input parsing or validation
- Database queries or ORM usage
- Cryptographic operations
- File system access with user-provided paths
- Permission checks or role management

Set to false for: internal refactoring, UI changes, documentation, configuration, logging, tests."""
```

Add routing for documentation-only PRs:

```python
def route_reviewers(state: ReviewState) -> list[str]:
    if not state.get("has_source_changes", True):
        return ["quality_reviewer"]  # docs-only: just prose quality
    targets = ["quality_reviewer"]
    if state.get("has_source_changes", True):
        targets.append("test_reviewer")
    if state.get("has_security_relevant_changes", False):
        targets.append("security_reviewer")
    return targets
```

Graceful degradation

When an agent fails, the system should degrade gracefully:

```python
async def safe_review(reviewer_fn, state, reviewer_name):
    try:
        return await asyncio.wait_for(reviewer_fn(state), timeout=30.0)
    except asyncio.TimeoutError:
        return {
            f"{reviewer_name}_findings": [],
            f"{reviewer_name}_verdict": "skipped",
        }
    except json.JSONDecodeError:
        return {
            f"{reviewer_name}_findings": [],
            f"{reviewer_name}_verdict": "skipped",
        }
```

The aggregator should note which reviewers were skipped and why.

Architecture simplification

After evaluation, you may discover a reviewer does not add enough value. If the test reviewer consistently produces shallow output that the quality reviewer could cover with a small prompt addition, merge them. Make this decision based on data, not assumptions.

Practice: Evaluate and improve your system

Instructions:

1. Create 3-5 reference test cases with known expected findings.
2. Evaluate each sub-agent individually: score on recall, precision, boundary adherence, and calibration.
3. Build a single-agent baseline and run both systems on the same test cases.
4. Compare quality, latency, and token cost between single-agent and multi-agent approaches.
5. Identify the top three issues from your evaluation.
6. For each issue, make one targeted change. Re-run test cases after each change.
7. Specifically: revise at least one prompt, remove unnecessary context from at least one agent, and add or refine at least one routing rule.
8. Document what improved and what trade-offs you made.

Expert's example:

I defined separate checks for each reviewer. The code quality reviewer should give concrete code-level comments, not vague praise. The test impact reviewer should clearly state whether tests need updates and suggest specific test cases. The security reviewer should point to specific risks, not generic warnings.

I compared my multi-agent code reviewer against a single-agent baseline. The multi-agent version produced more structured and role-specific feedback, but it took longer and used more tokens. On a PR with a subtle SQL injection vulnerability, the multi-agent security reviewer caught it while the single agent missed it.

After evaluation, I revised the system in three ways:

1. I narrowed the security reviewer prompt so it would stop flagging low-value issues. This reduced noise without missing real vulnerabilities.
2. I reduced the context passed to the aggregator so it focused on reviewer findings rather than raw inputs. This cut token usage by 40%.
3. I made the orchestrator skip the security reviewer for low-risk documentation-only PRs. This saved about 3 seconds and 2000 tokens per documentation PR.

This made the workflow faster, cheaper, and more relevant without removing the benefits of specialization.

Reflection

Optimization is never finished — you can always find another prompt tweak or routing rule. The practical question is: when is the system good enough? If the code reviewer runs in CI on every PR, consistency and low false-positive rates matter most. If it runs on-demand for critical reviews, depth and recall matter more. What criteria would you set for declaring your system ready for real use?
