"""
agent/fixgen.py

Proposes refactoring fixes as unified diffs (via Claude Opus 4.8), and
verifies them safely: apply_and_verify() copies the repo to a throwaway
tmp directory, applies the diff there, and runs the test suite -- it
never touches the caller's actual working tree.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from typing import Dict, Optional

from analyzers.base import Finding

FIX_MODEL = "claude-opus-4-8"

SYSTEM_PROMPT = """You are refactoring a specific piece of technical debt in a codebase.
You will be given a Finding (type, file, line range, description, metrics) and the current
source snippet with surrounding context. Propose a minimal, behavior-preserving fix.
Output ONLY a unified diff (the kind `git apply` accepts), starting with `--- a/<path>` and
`+++ b/<path>` headers. Do not include explanation text outside the diff. Keep the change as
small as possible while actually resolving the finding -- don't rewrite unrelated code."""


def propose_fix(finding: Finding, snippet: str) -> Dict:
    """Returns {"finding_id": ..., "diff": ...}. Requires ANTHROPIC_API_KEY;
    raises a clear error otherwise (there's no meaningful offline fallback
    for diff generation -- unlike scoring, this isn't something a cheap
    heuristic can approximate)."""
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise RuntimeError(
            "ANTHROPIC_API_KEY not set -- fix generation requires the live "
            "Claude API (Opus 4.8). Scoring and eval work offline; this step doesn't."
        )
    import anthropic
    client = anthropic.Anthropic()

    user_msg = (
        f"Finding: {finding.to_dict()}\n\n"
        f"Current source (file: {finding.file}):\n{snippet}\n\n"
        f"Produce a unified diff fixing this finding."
    )
    resp = client.messages.create(
        model=FIX_MODEL,
        max_tokens=1500,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_msg}],
    )
    diff_text = "".join(b.text for b in resp.content if b.type == "text").strip()
    diff_text = diff_text.removeprefix("```diff").removeprefix("```").removesuffix("```").strip()
    return {"finding_id": finding.id, "diff": diff_text}


def apply_and_verify(repo_root: str, diff_text: str, test_command: Optional[list] = None) -> Dict:
    """Copies repo_root to a tmp dir, applies diff_text there with `git apply`
    (falls back to `patch` if git isn't available), and runs tests.
    Returns {"applied": bool, "tests_passed": bool | None, "log": str}.
    Never mutates repo_root."""
    result = {"applied": False, "tests_passed": None, "log": ""}

    with tempfile.TemporaryDirectory() as tmp:
        sandbox = os.path.join(tmp, "repo")
        shutil.copytree(repo_root, sandbox, ignore=shutil.ignore_patterns(".git"))

        diff_path = os.path.join(tmp, "fix.diff")
        with open(diff_path, "w") as f:
            f.write(diff_text if diff_text.endswith("\n") else diff_text + "\n")

        apply_cmd = ["git", "apply", "--reject", "--whitespace=fix", diff_path] \
            if shutil.which("git") else ["patch", "-p1", "-i", diff_path]

        proc = subprocess.run(apply_cmd, cwd=sandbox, capture_output=True, text=True)
        result["log"] += f"$ {' '.join(apply_cmd)}\n{proc.stdout}\n{proc.stderr}\n"
        if proc.returncode != 0:
            result["applied"] = False
            return result
        result["applied"] = True

        cmd = test_command or _detect_test_command(sandbox)
        if cmd is None:
            result["tests_passed"] = None
            result["log"] += "\nNo test runner detected (no pytest/pyproject or package.json test script)."
            return result

        test_proc = subprocess.run(cmd, cwd=sandbox, capture_output=True, text=True, timeout=300)
        result["log"] += f"\n$ {' '.join(cmd)}\n{test_proc.stdout}\n{test_proc.stderr}"
        result["tests_passed"] = test_proc.returncode == 0
        return result


def _detect_test_command(sandbox: str):
    if os.path.exists(os.path.join(sandbox, "pytest.ini")) or \
       os.path.exists(os.path.join(sandbox, "pyproject.toml")) or \
       any(f.startswith("test_") for f in os.listdir(sandbox) if f.endswith(".py")):
        if shutil.which("pytest"):
            return ["pytest", "-q"]
    if os.path.exists(os.path.join(sandbox, "package.json")):
        if shutil.which("npm"):
            return ["npm", "test", "--silent"]
    return None
