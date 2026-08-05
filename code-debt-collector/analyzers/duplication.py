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

from analyzers.base import Finding


def jscpd_available() -> bool:
    return shutil.which("jscpd") is not None


def analyze_repo(repo_root: str) -> List[Finding]:
    if not jscpd_available():
        return []

    with tempfile.TemporaryDirectory() as tmp:
        report_path = os.path.join(tmp, "jscpd-report.json")
        cmd = [
            "jscpd", repo_root,
            "--reporters", "json",
            "--output", tmp,
            "--silent",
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
