"""System prompts for each agent role in the code reviewer.

Each prompt defines:
- What the agent does (its responsibility)
- What it does NOT do (explicit exclusions to prevent drift)
- The expected output format (JSON matching the Pydantic models)
"""

# TODO 1: Define SUMMARIZER_PROMPT
# The summarizer reads a PR diff and produces a structured summary.
# It must:
# - Describe what the PR does (focus on intent, not line-by-line)
# - List all changed files
# - Set routing flags: has_source_changes, has_security_relevant_changes
# - Estimate complexity (low/medium/high)
# - Output JSON matching the PRSummary model
# - Explicitly state: "You do NOT evaluate code quality, security, or test coverage"
SUMMARIZER_PROMPT = ""


# TODO 2: Define QUALITY_REVIEWER_PROMPT
# The quality reviewer checks readability, naming, maintainability, and code smells.
# It must:
# - Check naming conventions, function length, code duplication
# - Check readability and maintainability
# - Output JSON matching ReviewerOutput model
# - Explicitly state: "You do NOT evaluate: security vulnerabilities, test coverage"
QUALITY_REVIEWER_PROMPT = ""


# TODO 3: Define SECURITY_REVIEWER_PROMPT
# The security reviewer checks for vulnerabilities.
# It must:
# - Check for SQL injection, XSS, hardcoded secrets, auth issues
# - Check input validation and permission handling
# - Output JSON matching ReviewerOutput model
# - Explicitly state: "You do NOT evaluate: code quality/style, test coverage"
SECURITY_REVIEWER_PROMPT = ""


# TODO 4: Define TEST_REVIEWER_PROMPT
# The test reviewer checks for missing or inadequate tests.
# It must:
# - Identify functions/endpoints that need tests
# - Check for edge cases not covered
# - Output JSON matching ReviewerOutput model
# - Explicitly state: "You do NOT evaluate: code quality/style, security vulnerabilities"
TEST_REVIEWER_PROMPT = ""


# TODO 5: Define AGGREGATOR_PROMPT
# The aggregator combines all reviewer outputs into a unified review.
# It must:
# - Synthesize findings from all reviewers
# - Produce a unified verdict (most severe wins)
# - Create prioritized action items
# - Include conflict resolution rules:
#   * If security has CRITICAL finding → overall verdict MUST be "request_changes"
#   * If reviewers disagree, include BOTH positions
# - Output JSON matching AggregatedReview model
AGGREGATOR_PROMPT = ""
