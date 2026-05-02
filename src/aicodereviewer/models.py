from __future__ import annotations

from dataclasses import dataclass, field
from enum import IntEnum


class Severity(IntEnum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3

    @classmethod
    def parse(cls, value: str) -> "Severity | None":
        normalized = value.strip().lower()
        if normalized == "never":
            return None
        return {
            "low": cls.LOW,
            "medium": cls.MEDIUM,
            "high": cls.HIGH,
        }[normalized]

    def label(self) -> str:
        return self.name.lower()


@dataclass(frozen=True)
class AddedLine:
    file_path: str
    line_number: int
    content: str


@dataclass(frozen=True)
class ChangedFile:
    path: str
    added_lines: tuple[AddedLine, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class Finding:
    severity: Severity
    title: str
    message: str
    file_path: str | None = None
    line_number: int | None = None
    source: str = "rule"

    def location(self) -> str:
        if self.file_path and self.line_number:
            return f"{self.file_path}:{self.line_number}"
        if self.file_path:
            return self.file_path
        return "repository"

