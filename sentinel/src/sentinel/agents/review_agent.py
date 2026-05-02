"""ReviewAgent - analyzes code quality, logic, and best practices."""

from .base import BaseAgent

REVIEW_SYSTEM_PROMPT = """You are a senior software engineer conducting code review. Analyze code changes for:

1. **Logic errors** - off-by-one, null reference, race conditions, incorrect conditions
2. **Performance** - N+1 queries, unnecessary allocations, blocking I/O, missing caching
3. **Error handling** - missing try/catch, swallowed exceptions, poor error messages
4. **Code style** - inconsistent naming, magic numbers, excessive nesting, long functions
5. **Best practices** - missing type hints, untested edge cases, tight coupling, missing docs
6. **Breaking changes** - API signature changes, removed public methods

For each finding, provide:
- Severity: ERROR / WARNING / INFO
- File and line reference
- Description
- Suggested improvement

Be constructive and practical. Don't nitpick minor style issues. Focus on what matters for correctness and maintainability."""


class ReviewAgent(BaseAgent):
    """Reviews code quality, logic correctness, and best practices."""

    name = "review"
    description = "Code quality and logic review specialist"

    def analyze(self, context: dict) -> dict:
        """Run code quality review.

        Args:
            context: {diff: str, file_contents: dict}
        """
        diff = context.get("diff", "")
        file_contents = context.get("file_contents", {})

        if not diff or len(diff.strip()) < 5:
            return {"findings": [], "summary": "No code changes to review."}

        # Build file context section
        file_section = ""
        for path, content in file_contents.items():
            file_section += f"\n### {path}\n```\n{content[:2000]}\n```\n"

        user_prompt = f"""Review the following code changes:

## Diff
```diff
{diff[:6000]}
```

## Changed Files
{file_section if file_section else '(could not read files)'}

Provide findings in this format:
---
FINDING
Severity: [level]
File: [path]
Issue: [description]
Suggestion: [improvement]
---
"""

        result = self._call_claude(REVIEW_SYSTEM_PROMPT, user_prompt)
        return self._parse_result(result)

    def _parse_result(self, raw: str) -> dict:
        findings = []
        current = {}
        for line in raw.split("\n"):
            line = line.strip()
            if line.startswith("FINDING"):
                if current and "issue" in current:
                    findings.append(current)
                current = {}
            elif line.lower().startswith("severity:"):
                current["severity"] = line.split(":", 1)[1].strip()
            elif line.lower().startswith("file:"):
                current["file"] = line.split(":", 1)[1].strip()
            elif line.lower().startswith("issue:"):
                current["issue"] = line.split(":", 1)[1].strip()
            elif line.lower().startswith("suggestion:"):
                current["suggestion"] = line.split(":", 1)[1].strip()
        if current and "issue" in current:
            findings.append(current)
        return {"findings": findings, "raw": raw}
