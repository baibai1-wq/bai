"""CLI entry point for Sentinel."""

import argparse
import sys

from sentinel.config import Config
from sentinel.analyzer import Analyzer


def main():
    parser = argparse.ArgumentParser(
        prog="sentinel",
        description="AI-powered code review assistant with multi-agent architecture",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  sentinel review                  # Review uncommitted changes
  sentinel review --staged         # Review staged changes
  sentinel review --target HEAD~3  # Review last 3 commits
  sentinel review -o report.md     # Save report to file
        """,
    )

    sub = parser.add_subparsers(dest="command", help="Commands")

    # review command
    review_parser = sub.add_parser("review", help="Run full code review pipeline")
    review_parser.add_argument(
        "--target", default="HEAD",
        help="Git diff target (default: HEAD for unstaged, HEAD~1 for staged)"
    )
    review_parser.add_argument(
        "--staged", action="store_true",
        help="Review staged changes instead of unstaged"
    )
    review_parser.add_argument(
        "-o", "--output", default=None,
        help="Save report to file (default: print to stdout)"
    )
    review_parser.add_argument(
        "--api-key", default=None,
        help="Anthropic API key (or set ANTHROPIC_API_KEY env var)"
    )
    review_parser.add_argument(
        "--model", default="claude-sonnet-4-6",
        help="Claude model to use (default: claude-sonnet-4-6)"
    )

    args = parser.parse_args()

    if args.command != "review":
        parser.print_help()
        sys.exit(1)

    # Build config
    config = Config(
        api_key=args.api_key or Config().api_key,
        model=args.model,
    )

    try:
        config.validate()
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        print("Set ANTHROPIC_API_KEY environment variable or use --api-key", file=sys.stderr)
        sys.exit(1)

    # Run analysis
    print("Sentinel v1.0.0 - Running multi-agent code review...\n")
    print(f"  Model: {config.model}")
    print(f"  Target: {args.target}")
    print(f"  Staged: {args.staged}")
    print()

    analyzer = Analyzer(config)
    report = analyzer.run(target=args.target, staged=args.staged)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"Report saved to {args.output}")
    else:
        print(report)


if __name__ == "__main__":
    main()
