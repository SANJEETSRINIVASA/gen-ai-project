"""
analyzers/base.py

The Finding schema — the stable contract everything else in this project
depends on (analyzers produce them, scoring.py scores them, fixgen.py fixes
them, roadmap.py renders them, eval/ grades them).
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field, asdict
from typing import Optional, Dict, Any, List


FINDING_TYPES = (
    "long_function",
    "high_complexity",
    "duplication",
    "missing_tests",
    "dead_code",
    "long_parameter_list",
    "missing_docstring",
    "unused_import",
    "unused_variable",
    "magic_number",
)


def make_id(finding_type: str, file: str, line_start: int) -> str:
    """Stable, content-derived id so re-scans don't churn ids."""
    h = hashlib.sha1(f"{finding_type}:{file}:{line_start}".encode()).hexdigest()[:10]
    return f"{finding_type}-{h}"


@dataclass
class Finding:
    type: str  # one of FINDING_TYPES
    file: str  # path relative to repo root
    line_start: int
    line_end: int
    description: str
    symbol: Optional[str] = None  # function/class name, if applicable
    metric: Dict[str, Any] = field(default_factory=dict)  # e.g. {"complexity": 14}
    evidence: Optional[str] = None  # short code excerpt
    severity: Optional[str] = None  # filled in later by heuristics; impact/effort by scoring.py
    id: str = ""

    def __post_init__(self):
        if not self.id:
            self.id = make_id(self.type, self.file, self.line_start)
        if self.type not in FINDING_TYPES:
            raise ValueError(f"Unknown finding type: {self.type!r}")

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> "Finding":
        return Finding(**d)


def write_findings(findings: List[Finding], path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump([fnd.to_dict() for fnd in findings], f, indent=2)


def read_findings(path: str) -> List[Finding]:
    with open(path, encoding="utf-8") as f:
        raw = json.load(f)
    return [Finding.from_dict(d) for d in raw]
