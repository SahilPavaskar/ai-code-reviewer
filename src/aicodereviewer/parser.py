from __future__ import annotations

import re

from .models import AddedLine, ChangedFile


_NEW_FILE_RE = re.compile(r"^\+\+\+ b/(.+)$")
_HUNK_RE = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")


def parse_unified_diff(diff_text: str) -> list[ChangedFile]:
    files: dict[str, list[AddedLine]] = {}
    current_file: str | None = None
    new_line_number = 0

    for raw_line in diff_text.splitlines():
        file_match = _NEW_FILE_RE.match(raw_line)
        if file_match:
            current_file = file_match.group(1)
            files.setdefault(current_file, [])
            continue

        hunk_match = _HUNK_RE.match(raw_line)
        if hunk_match:
            new_line_number = int(hunk_match.group(1))
            continue

        if current_file is None or raw_line.startswith("+++ "):
            continue

        if raw_line.startswith("+") and not raw_line.startswith("+++"):
            files[current_file].append(
                AddedLine(
                    file_path=current_file,
                    line_number=new_line_number,
                    content=raw_line[1:],
                )
            )
            new_line_number += 1
            continue

        if raw_line.startswith("-") and not raw_line.startswith("---"):
            continue

        if raw_line.startswith("\\"):
            continue

        if new_line_number:
            new_line_number += 1

    return [
        ChangedFile(path=path, added_lines=tuple(lines))
        for path, lines in files.items()
        if lines
    ]

