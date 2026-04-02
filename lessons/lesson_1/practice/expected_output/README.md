# Multi-Agent Code Reviewer

An automated code reviewer built with LangGraph that uses specialized sub-agents
to review pull requests across multiple dimensions: code quality, security, and test coverage.

## Module Structure

This project is built progressively across 7 lessons:
1. Single-agent baseline
2. Role decomposition and prompts
3. LangGraph skeleton
4. Communication patterns and routing
5. Full workflow implementation
6. Conflict resolution
7. Evaluation and optimization

## Setup

```bash
uv sync
export ANTHROPIC_API_KEY=your-key-here
```

## Usage

```bash
uv run python main.py
```
