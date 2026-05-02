from __future__ import annotations

import re
from collections.abc import Iterable

from .models import ChangedFile, Finding, Severity


SECRET_RE = re.compile(
    r"(?i)(api[_-]?key|secret|token|password)\s*[:=]\s*['\"]?[A-Za-z0-9_\-./+=]{12,}"
)
AWS_KEY_RE = re.compile(r"AKIA[0-9A-Z]{16}")
PRIVATE_KEY_RE = re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----")
SHELL_TRUE_RE = re.compile(r"\bshell\s*=\s*True\b")
PICKLE_RE = re.compile(r"\b(pickle\.loads?|yaml\.load)\s*\(")
BARE_EXCEPT_RE = re.compile(r"^\s*except\s*:\s*$")
PASS_IN_EXCEPT_RE = re.compile(r"^\s*(pass|return\s+None)\s*(#.*)?$")
SQL_CONCAT_RE = re.compile(r"(?i)(select|insert|update|delete).*(\+|f['\"])")
TODO_RE = re.compile(r"(?i)\b(todo|fixme|hack)\b")

TEST_PATH_RE = re.compile(r"(^|/)(tests?|specs?)/|(_test|\.test|_spec|\.spec)\.")


def run_rules(files: Iterable[ChangedFile]) -> list[Finding]:
    findings: list[Finding] = []
    changed_paths: list[str] = []

    for changed_file in files:
        changed_paths.append(changed_file.path)
        previous_line = ""
        for line in changed_file.added_lines:
            content = line.content
            checks = [
                (SECRET_RE.search(content), Severity.HIGH, "Possible hardcoded secret", "Move secrets to environment variables or a managed secret store."),
                (AWS_KEY_RE.search(content), Severity.HIGH, "AWS access key pattern", "This resembles an AWS access key. Rotate it if it is real and remove it from source control."),
                (PRIVATE_KEY_RE.search(content), Severity.HIGH, "Private key committed", "Private keys should never be committed. Use secret storage and rotate the key."),
                (SHELL_TRUE_RE.search(content), Severity.HIGH, "Shell command built with shell=True", "Prefer argument arrays with shell=False. If shell=True is necessary, validate or quote all user-controlled input."),
                (PICKLE_RE.search(content), Severity.HIGH, "Unsafe deserialization", "Do not deserialize untrusted data with pickle or unsafe YAML loaders."),
                (SQL_CONCAT_RE.search(content), Severity.MEDIUM, "Possible SQL string construction", "Use parameterized queries instead of building SQL with concatenation or interpolation."),
                (BARE_EXCEPT_RE.search(content), Severity.MEDIUM, "Bare except block", "Catch specific exception types so real failures are not hidden."),
                (TODO_RE.search(content), Severity.LOW, "Temporary marker added", "Resolve TODO/FIXME/HACK markers or link them to tracked follow-up work."),
            ]
            for matched, severity, title, message in checks:
                if matched:
                    findings.append(
                        Finding(
                            severity=severity,
                            title=title,
                            message=message,
                            file_path=line.file_path,
                            line_number=line.line_number,
                        )
                    )

            if "except" in previous_line and PASS_IN_EXCEPT_RE.match(content):
                findings.append(
                    Finding(
                        severity=Severity.MEDIUM,
                        title="Exception swallowed",
                        message="Avoid silently ignoring exceptions. Log context or handle the failure explicitly.",
                        file_path=line.file_path,
                        line_number=line.line_number,
                    )
                )

            previous_line = content

    if changed_paths and not any(TEST_PATH_RE.search(path) for path in changed_paths):
        findings.append(
            Finding(
                severity=Severity.LOW,
                title="No test files changed",
                message="This diff does not include obvious test updates. Confirm existing tests cover the behavior change.",
                source="rule",
            )
        )

    return findings

