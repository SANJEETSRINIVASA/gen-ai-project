"""
analyzers/duplication.py

Shells out to `jscpd` (polyglot copy-paste detector, npm i -g jscpd) for
duplication findings across Python/JS/TS. If jscpd isn't on PATH this
analyzer returns an empty list rather than failing -- duplication recall
is simply 0 until jscpd is installed, which is the documented, expected
behavior for a from-scratch environment.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import os
from typing import List

from analyzers.base import Finding, IGNORE_DIRS


def jscpd_available() -> bool:
    return shutil.which("jscpd") is not None


def analyze_repo(repo_root: str) -> List[Finding]:
    if not jscpd_available():
        return []

    with tempfile.TemporaryDirectory() as tmp:
        report_path = os.path.join(tmp, "jscpd-report.json")
        # jscpd walks repo_root itself, so exclude vendored/build dirs (the same
        # set the Python walker skips) or it reports duplication inside .venv and
        # node_modules. --ignore takes comma-separated globs.
        ignore = ",".join(f"**/{d}/**" for d in sorted(IGNORE_DIRS))
        cmd = [
            "jscpd", repo_root,
            "--reporters", "json",
            "--output", tmp,
            "--silent",
            "--ignore", ignore,
            # Restrict to the code languages this analyzer claims to cover. Without
            # this jscpd also flags prose duplication in README/ARCHITECTURE
            # markdown, which isn't the code-debt this tool reports on.
            "--format", "python,javascript,jsx,typescript,tsx",
            "--min-lines", "5",
            "--min-tokens", "50",
        ]
        try:
            subprocess.run(cmd, capture_output=True, timeout=120, check=False)
        except (subprocess.SubprocessError, OSError):
            return []

        json_out = os.path.join(tmp, "jscpd-report.json")
        if not os.path.exists(json_out):
            return []
        with open(json_out) as f:
            report = json.load(f)

    findings: List[Finding] = []
    for dup in report.get("duplicates", []):
        first = dup["firstFile"]
        rel = os.path.relpath(first["name"], repo_root)
        findings.append(Finding(
            type="duplication",
            file=rel,
            line_start=first["start"],
            line_end=first["end"],
            description=(
                f"{dup.get('lines', '?')} duplicated lines shared with "
                f"{os.path.relpath(dup['secondFile']['name'], repo_root)}"
            ),
            metric={
                "lines": dup.get("lines"),
                "tokens": dup.get("tokens"),
                "duplicate_of": os.path.relpath(dup["secondFile"]["name"], repo_root),
            },
        ))
    return findings
