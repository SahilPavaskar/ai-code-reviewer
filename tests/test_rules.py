import unittest

from aicodereviewer.models import AddedLine, ChangedFile, Severity
from aicodereviewer.rules import run_rules


class RuleTests(unittest.TestCase):
    def test_detects_secret_and_missing_tests(self):
        files = [
            ChangedFile(
                path="app.py",
                added_lines=(
                    AddedLine("app.py", 10, 'api_key = "abc123456789abcdef"'),
                ),
            )
        ]

        findings = run_rules(files)

        self.assertTrue(any(finding.severity == Severity.HIGH for finding in findings))
        self.assertTrue(any(finding.title == "No test files changed" for finding in findings))


    def test_does_not_warn_missing_tests_when_test_changed(self):
        files = [
            ChangedFile(
                path="tests/test_app.py",
                added_lines=(AddedLine("tests/test_app.py", 5, "def test_ok(): pass"),),
            )
        ]

        findings = run_rules(files)

        self.assertFalse(any(finding.title == "No test files changed" for finding in findings))


if __name__ == "__main__":
    unittest.main()
