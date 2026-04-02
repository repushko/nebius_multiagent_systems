"""Optimization utilities for the code reviewer pipeline."""


def optimize_security_prompt(original_prompt: str) -> str:
    """Enhance the security prompt with explicit severity criteria."""
    severity_criteria = """

IMPORTANT — Severity classification:
- CRITICAL: Only for directly exploitable vulnerabilities. Examples: SQL injection with user input,
  remote code execution, authentication bypass, hardcoded production credentials.
- WARNING: Risky patterns that could become vulnerabilities under certain conditions. Examples:
  missing input validation, overly permissive CORS, session management concerns.
- Do NOT report INFO-level issues. Only report CRITICAL and WARNING findings.
  Theoretical concerns without a realistic attack vector should be excluded."""

    return original_prompt.rstrip() + severity_criteria


def optimize_aggregator_context(state: dict) -> str:
    """Build aggregator input without the raw diff to save tokens."""
    parts = [f"PR Summary:\n{state.get('summary', 'Not available')}"]

    quality = state.get("quality_review")
    if quality:
        parts.append(f"Quality Review:\n{quality}")

    security = state.get("security_review")
    if security:
        parts.append(f"Security Review:\n{security}")

    test = state.get("test_review")
    if test:
        parts.append(f"Test Review:\n{test}")

    return "\n\n".join(parts)


def should_skip_reviewer(reviewer: str, state: dict) -> bool:
    """Determine if a reviewer can be safely skipped."""
    if reviewer == "review_quality":
        return False  # Never skip quality

    diff = state.get("diff", "")

    if reviewer == "review_security":
        security_indicators = [
            "SELECT ", "INSERT ", "DELETE ", "UPDATE ",
            "import auth", "from auth", "get_current_user",
            "@router.", "@app.", "def endpoint",
        ]
        has_security_content = any(
            indicator in diff for indicator in security_indicators
        )
        return not has_security_content

    if reviewer == "review_tests":
        return not state.get("has_source_changes", False)

    return False
