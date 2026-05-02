from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .ai import review_with_openai
from .gitdiff import GitDiffError, collect_diff
from .models import Severity
from .parser import parse_unified_diff
from .report import render
from .rules import run_rules


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="AI-assisted code reviewer for git diffs.")
    parser.add_argument("--mode", choices=["staged", "unstaged", "all"], default="unstaged")
    parser.add_argument("--base", help="Base ref for branch comparison, for example main")
    parser.add_argument("--head", help="Head ref for branch comparison, for example HEAD")
    parser.add_argument("--diff-file", help="Read a unified diff from a file instead of git")
    parser.add_argument("--ai", action="store_true", help="Enable OpenAI-compatible model review")
    parser.add_argument("--model", help="Model name for AI review")
    parser.add_argument("--format", choices=["text", "markdown", "json"], default="text")
    parser.add_argument(
        "--fail-on",
        choices=["high", "medium", "low", "never"],
        default="never",
        help="Exit non-zero when a finding at this severity or higher is present",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if bool(args.base) != bool(args.head):
        print("--base and --head must be provided together.", file=sys.stderr)
        return 2

    if args.diff_file:
        try:
            diff_text = Path(args.diff_file).read_text(encoding="utf-8")
        except OSError as exc:
            print(f"Unable to read diff file: {exc}", file=sys.stderr)
            return 2
    else:
        try:
            diff_text = collect_diff(mode=args.mode, base=args.base, head=args.head)
        except GitDiffError as exc:
            print(f"Unable to collect git diff: {exc}", file=sys.stderr)
            return 2

    if not diff_text.strip():
        print(render([], args.format))
        return 0

    changed_files = parse_unified_diff(diff_text)
    findings = run_rules(changed_files)
    if args.ai:
        findings.extend(review_with_openai(diff_text, model=args.model))

    print(render(findings, args.format))
    threshold = Severity.parse(args.fail_on)
    if threshold and any(finding.severity >= threshold for finding in findings):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
