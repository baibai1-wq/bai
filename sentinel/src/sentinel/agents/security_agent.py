"""SecurityAgent - scans code for security vulnerabilities."""

from .base import BaseAgent

SECURITY_SYSTEM_PROMPT = """You are a senior application security engineer. Analyze code changes for security vulnerabilities.

Focus on OWASP Top 10 issues:
1. SQL Injection - unsanitized user input in SQL queries
2. XSS - unescaped output in HTML/JS context
3. Hardcoded secrets - API keys, passwords, tokens in source code
4. Command injection - user input passed to shell commands
5. Path traversal - unsanitized file paths
6. Insecure deserialization - pickle, yaml.load, eval usage
7. Missing authentication/authorization checks
8. Weak cryptography - MD5, SHA1, hardcoded IVs
9. Information exposure - stack traces, debug info in production
10. Unsafe file operations - user-controlled file writes

For each finding, provide:
- Severity: CRITICAL / HIGH / MEDIUM / LOW
- File and line reference
- Description of the vulnerability
- Suggested fix with code example

If no issues found, say so clearly. Be thorough but avoid false positives."""


class SecurityAgent(BaseAgent):
    """Scans code changes for security vulnerabilities."""

    name = "security"
    description = "Security vulnerability scanner using OWASP Top 10 framework"

    def analyze(self, context: dict) -> dict:
        """Run security analysis on the diff/ code.

        Args:
            context: {diff: str, file_contents: dict}
        """
        diff = context.get("diff", "")
        if not diff or len(diff.strip()) < 5:
            return {"findings": [], "summary": "Not enough code changes to analyze."}

        user_prompt = f"""Analyze the following git diff for security vulnerabilities:

```diff
{diff[:8000]}
```

Provide findings in this JSON-like format:
---
FINDING
Severity: [level]
File: [path]
Issue: [description]
Fix: [suggested fix]
---
"""

        result = self._call_claude(SECURITY_SYSTEM_PROMPT, user_prompt)
        return self._parse_result(result)

    def _parse_result(self, raw: str) -> dict:
        """Parse Claude's response into structured findings."""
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
            elif line.lower().startswith("fix:"):
                current["fix"] = line.split(":", 1)[1].strip()
        if current and "issue" in current:
            findings.append(current)
        return {"findings": findings, "raw": raw}
