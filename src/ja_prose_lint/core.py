from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, ClassVar, Protocol, runtime_checkable

ParsedLine = tuple[str, int, str]


@dataclass(frozen=True)
class Location:
    file: str
    file_name: str
    line: int
    context: str
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Finding:
    detector: str
    text: str
    locations: tuple[Location, ...]
    count: int
    severity: str = "medium"
    extra: dict[str, Any] = field(default_factory=dict)


@runtime_checkable
class Detector(Protocol):
    name: ClassVar[str]
    description: ClassVar[str]
    severity: ClassVar[str]

    def detect(self, parsed_lines: list[ParsedLine]) -> list[Finding]:
        ...
