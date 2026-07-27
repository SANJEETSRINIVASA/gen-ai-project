"""
analyzers/unused_code.py

Shells out to `ruff` (pip install ruff) for unused-import (F401) and
unused-local-variable (F841) findings. Deliberately doesn't hand-roll AST
scope analysis -- local-variable liveness with closures, comprehensions,
augmented assignment, and __all__ re-exports is exactly the edge-case
swamp ruff already handles correctly (same "don't reinvent grep"
reasoning as analyzers/dead_code.py's plain-text approach for module-level
defs).

If `ruff` isn't on PATH, returns zero findings rather than failing --
recall for unused_import/unused_variable is 0 until it's installed,
mirroring analyzers/duplication.py's jscpd-degradation pattern.

No double-reporting with analyzers/dead_code.py: that analyzer covers
unused top-level functions/classes; this one covers imports and local
variables. They don't overlap by construction.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from typing import List, Optional

from analyzers.base import Finding, IGNORE_DIRS

_CODE_TO_TYPE = {
    "F401": "unused_import",
    "F841": "unused_variable",
}

_SYMBOL_RE = re.compile(r"`([^`]+)`")


def ruff_available() -> bool:
    return shutil.which("ruff") is not None


def _symbol_from_message(message: str) -> Optional[str]:
    """ruff's F401/F841 messages always quote the identifier in backticks,
    e.g. "`os` imported but unused" -- pull it out for consistency with
    every other analyzer's `symbol` field (ruff's JSON doesn't give it to
    us structured)."""
    m = _SYMBOL_RE.search(message)
    return m.group(1) if m else None


def analyze_repo(repo_root: str) -> List[Finding]:
    if not ruff_available():
        return []

    # Ruff walks repo_root itself, so it must be told to skip vendored/build dirs
    # too -- otherwise it scans .venv and returns tens of thousands of findings from
    # third-party code. --force-exclude makes the excludes apply even though
    # repo_root is passed explicitly on the command line (without it, ruff ignores
    # its exclude list for directly-named paths).
    exclude = ",".join(sorted(IGNORE_DIRS))
    cmd = ["ruff", "check", "--select", "F401,F841", "--output-format", "json",
           "--exclude", exclude, "--force-exclude", repo_root]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120, check=False)
    except (subprocess.SubprocessError, OSError):
        return []

    try:
        items = json.loads(proc.stdout or "[]")
    except json.JSONDecodeError:
        return []

    findings: List[Finding] = []
    for item in items:
        ftype = _CODE_TO_TYPE.get(item.get("code"))
        if ftype is None:
            continue  # not one of the two rules we asked for

        rel = os.path.relpath(item["filename"], repo_root)
        line = item["location"]["row"]
        end_line = item.get("end_location", {}).get("row", line)
        message = item.get("message", "")

        findings.append(Finding(
            type=ftype,
            file=rel,
            line_start=line,
            line_end=end_line,
            symbol=_symbol_from_message(message),
            description=message,
            metric={"code": item.get("code")},
        ))
    return findings
