from __future__ import annotations

import json
from collections import defaultdict

from .models import Finding, Severity


def render(findings: list[Finding], output_format: str) -> str:
    if output_format == "json":
        return _json(findings)
    if output_format == "markdown":
        return _markdown(findings)
    return _text(findings)


def _text(findings: list[Finding]) -> str:
    if not findings:
        return "No findings. Nice and clean."
    lines = [f"Found {len(findings)} finding(s)."]
    for finding in sorted(findings, key=lambda item: item.severity, reverse=True):
        lines.append(
            f"[{finding.severity.label()}] {finding.location()} - {finding.title}: {finding.message}"
        )
    return "\n".join(lines)


def _markdown(findings: list[Finding]) -> str:
    lines = ["## AI Code Review", ""]
    if not findings:
        lines.append("No findings. Nice and clean.")
        return "\n".join(lines)

    lines.append(f"Found {len(findings)} finding(s).")
    grouped: dict[Severity, list[Finding]] = defaultdict(list)
    for finding in findings:
        grouped[finding.severity].append(finding)

    for severity in (Severity.HIGH, Severity.MEDIUM, Severity.LOW):
        if severity not in grouped:
            continue
        lines.extend(["", f"### {severity.label().title()}"])
        for finding in grouped[severity]:
            lines.append(f"- `{finding.location()}` {finding.title}")
            lines.append(f"  {finding.message}")
    return "\n".join(lines)


def _json(findings: list[Finding]) -> str:
    return json.dumps(
        [
            {
                "severity": finding.severity.label(),
                "title": finding.title,
                "message": finding.message,
                "file_path": finding.file_path,
                "line_number": finding.line_number,
                "source": finding.source,
            }
            for finding in findings
        ],
        indent=2,
    )

