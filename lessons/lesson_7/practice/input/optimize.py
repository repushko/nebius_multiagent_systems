"""Optimization utilities for the code reviewer pipeline.

Three targeted optimizations:
1. Security prompt refinement — reduce noise with explicit severity criteria
2. Aggregator context reduction — remove the full diff from aggregator input
3. Smarter routing — skip irrelevant reviewers more aggressively
"""


# TODO 1: Implement optimize_security_prompt
# Takes the original security prompt string.
# Returns an enhanced prompt that:
# - Adds explicit severity criteria:
#   CRITICAL: only for directly exploitable vulnerabilities (SQL injection, RCE, auth bypass)
#   WARNING: risky patterns that could become vulnerabilities
# - Instructs the reviewer to ONLY report CRITICAL and WARNING issues (filter out INFO)
# - Keeps all other aspects of the original prompt unchanged
def optimize_security_prompt(original_prompt: str) -> str:
    pass


# TODO 2: Implement optimize_aggregator_context
# Takes the full state dict.
# Returns a string with ONLY:
#   - The summary
#   - Quality review output
#   - Security review output (if present)
#   - Test review output (if present)
# Does NOT include the raw diff (saves tokens).
def optimize_aggregator_context(state: dict) -> str:
    pass


# TODO 3: Implement should_skip_reviewer
# Takes reviewer name ("review_security" or "review_tests") and state dict.
# Returns True if the reviewer should be skipped.
# Rules:
# - Skip "review_security" if the diff contains no database queries (SELECT, INSERT, DELETE, UPDATE),
#   no auth-related imports, and no endpoint definitions
# - Skip "review_tests" if has_source_changes is False
# - Never skip "review_quality"
def should_skip_reviewer(reviewer: str, state: dict) -> bool:
    pass
