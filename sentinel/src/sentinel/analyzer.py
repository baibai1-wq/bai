"""Core analyzer that orchestrates the multi-agent pipeline."""

from sentinel.config import Config
from sentinel.agents.diff_agent import DiffAgent
from sentinel.agents.security_agent import SecurityAgent
from sentinel.agents.review_agent import ReviewAgent
from sentinel.agents.report_agent import ReportAgent


class Analyzer:
    """Orchestrates the multi-agent code review pipeline.

    Pipeline:
    1. DiffAgent → gathers code changes and context
    2. SecurityAgent → scans for vulnerabilities
    3. ReviewAgent → reviews code quality
    4. ReportAgent → generates final Markdown report
    """

    def __init__(self, config: Config):
        self.config = config
        self.diff_agent = DiffAgent(config)
        self.security_agent = SecurityAgent(config)
        self.review_agent = ReviewAgent(config)
        self.report_agent = ReportAgent(config)

    def run(self, target: str = "HEAD", staged: bool = False) -> str:
        """Run the full review pipeline and return a Markdown report.

        Args:
            target: Git ref to diff against (default: HEAD = HEAD~1)
            staged: If True, review staged changes only
        """
        # Phase 1: Diff gathering
        diff_context = self.diff_agent.analyze({"target": target, "staged": staged})
        diff = diff_context["diff"]
        file_contents = diff_context["file_contents"]
        changed_files = diff_context["changed_files"]

        if not diff or len(diff.strip()) < 5:
            return "No code changes found. Make sure you have uncommitted changes, or specify a different diff target."

        # Phase 2 & 3: Parallel analysis (security + quality)
        analysis_context = {"diff": diff, "file_contents": file_contents}
        security_result = self.security_agent.analyze(analysis_context)
        review_result = self.review_agent.analyze(analysis_context)

        # Phase 4: Report generation
        report = self.report_agent.generate_markdown(
            security_result=security_result,
            review_result=review_result,
            changed_files=changed_files,
            diff_length=diff_context["diff_length"],
        )
        return report
