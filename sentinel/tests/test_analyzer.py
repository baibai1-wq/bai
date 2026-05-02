"""Tests for Sentinel analyzer pipeline."""

import pytest
from sentinel.config import Config
from sentinel.analyzer import Analyzer
from sentinel.agents.report_agent import ReportAgent


class TestReportAgent:
    def test_count_by_severity(self):
        agent = ReportAgent(Config(api_key="test"))
        findings = [
            {"severity": "CRITICAL", "file": "a.py"},
            {"severity": "HIGH", "file": "b.py"},
            {"severity": "HIGH", "file": "c.py"},
        ]
        assert agent._count(findings, "CRITICAL") == 1
        assert agent._count(findings, "HIGH") == 2
        assert agent._count(findings, "LOW") == 0

    def test_generate_empty_report(self):
        agent = ReportAgent(Config(api_key="test"))
        report = agent.generate_markdown(
            security_result={"findings": []},
            review_result={"findings": []},
            changed_files=[],
            diff_length=0,
        )
        assert "All Clear" in report
        assert "Sentinel" in report

    def test_generate_report_with_issues(self):
        agent = ReportAgent(Config(api_key="test"))
        report = agent.generate_markdown(
            security_result={
                "findings": [
                    {"severity": "HIGH", "file": "src/app.py", "issue": "SQL injection risk", "fix": "Use parameterized queries"}
                ]
            },
            review_result={
                "findings": [
                    {"severity": "WARNING", "file": "src/app.py", "issue": "Missing error handling", "suggestion": "Add try/except block"}
                ]
            },
            changed_files=["src/app.py"],
            diff_length=500,
        )
        assert "SQL injection" in report
        assert "Missing error handling" in report
        assert "Security Findings" in report
        assert "Code Quality Findings" in report
        assert "src/app.py" in report

    def test_format_finding_security(self):
        agent = ReportAgent(Config(api_key="test"))
        finding = {"severity": "CRITICAL", "file": "x.py", "issue": "Hardcoded secret", "fix": "Use env var"}
        formatted = agent._format_finding(1, finding, "security")
        assert "CRITICAL" in formatted
        assert "x.py" in formatted
        assert "Hardcoded secret" in formatted
        assert "Use env var" in formatted
