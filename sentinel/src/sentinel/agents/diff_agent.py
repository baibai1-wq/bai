"""DiffAgent - parses git diffs and prepares analysis context."""

import subprocess
import os

from .base import BaseAgent


class DiffAgent(BaseAgent):
    """Extracts and structures code changes from git history."""

    name = "diff"
    description = "Parses git diffs and prepares structured analysis context"

    def get_diff(self, target: str = "HEAD", staged: bool = False) -> str:
        """Get git diff for analysis.

        Args:
            target: Git ref to diff against (default: HEAD~1)
            staged: If True, diff staged changes only
        """
        try:
            if staged:
                result = subprocess.run(
                    ["git", "diff", "--cached"],
                    capture_output=True, text=True, timeout=10,
                )
            else:
                result = subprocess.run(
                    ["git", "diff", target],
                    capture_output=True, text=True, timeout=10,
                )
            return result.stdout if result.returncode == 0 else ""
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return ""

    def get_changed_files(self, target: str = "HEAD") -> list[str]:
        """Get list of changed files."""
        try:
            result = subprocess.run(
                ["git", "diff", "--name-only", target],
                capture_output=True, text=True, timeout=10,
            )
            if result.returncode == 0:
                return [f for f in result.stdout.strip().split("\n") if f]
        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass
        return []

    def read_file(self, path: str) -> str | None:
        """Read a file's content if it exists."""
        try:
            with open(path, "r", encoding="utf-8") as f:
                return f.read()
        except (FileNotFoundError, UnicodeDecodeError, PermissionError):
            return None

    def analyze(self, context: dict) -> dict:
        """Parse diff and gather code context.

        Args:
            context: {target: str, staged: bool}
        """
        target = context.get("target", "HEAD")
        staged = context.get("staged", False)

        diff = self.get_diff(target=target, staged=staged)
        changed_files = self.get_changed_files(target=target)

        # Read contents of changed files (up to 5 files, 200 lines each)
        file_contents = {}
        for f in changed_files[:5]:
            content = self.read_file(f)
            if content:
                lines = content.split("\n")
                if len(lines) > 200:
                    content = "\n".join(lines[:200]) + "\n... (truncated)"
                file_contents[f] = content

        return {
            "diff": diff,
            "changed_files": changed_files,
            "file_contents": file_contents,
            "diff_length": len(diff),
        }
