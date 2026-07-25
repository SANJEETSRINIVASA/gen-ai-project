"""
agent/fixgen.py

Proposes refactoring fixes as unified diffs (via an LLM, see
agent/llm_client.py), and verifies them safely: apply_and_verify() copies
the repo to a throwaway tmp directory, applies the diff there, and runs
the test suite -- it never touches the caller's actual working tree.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
from typing import Dict, Optional

from analyzers.base import Finding
from agent import llm_client

SYSTEM_PROMPT = """You are refactoring a specific piece of technical debt in a codebase.
You will be given a Finding (type, file, line range, description, metrics) and the current
source snippet with surrounding context. Propose a minimal, behavior-preserving fix.
Output ONLY a unified diff (the kind `git apply` accepts), starting with `--- a/<path>` and
`+++ b/<path>` headers. Do not include explanation text outside the diff. Keep the change as
small as possible while actually resolving the finding -- don't rewrite unrelated code."""

MAX_FIX_ATTEMPTS = 2  # retries let the model self-correct a malformed diff instead of giving up

_DIFF_HEADER_RE = re.compile(r"^--- (a/|/dev/null)")
_DIFF_PLUS_RE = re.compile(r"^\+\+\+ (b/|/dev/null)")
_HUNK_RE = re.compile(r"^@@ .* @@")


def _extract_diff(text: str) -> str:
    """Some models (Groq's Llama in particular) wrap the diff in prose, or
    emit more than one candidate diff in one response. Salvage every
    well-formed unified-diff fragment (--- a/... / +++ b/... / @@ hunk @@ /
    body lines) and concatenate them, discarding surrounding prose -- git
    apply is happy with multiple concatenated file patches."""
    lines = text.splitlines()
    out = []
    i, n = 0, len(lines)
    while i < n:
        if _DIFF_HEADER_RE.match(lines[i]) and i + 1 < n and _DIFF_PLUS_RE.match(lines[i + 1]):
            out.extend(lines[i:i + 2])
            i += 2
            while i < n and (_HUNK_RE.match(lines[i]) or lines[i].startswith((" ", "+", "-", "\\"))):
                out.append(lines[i])
                i += 1
        else:
            i += 1
    return "\n".join(out)


def propose_fix(finding: Finding, snippet: str) -> Dict:
    """Returns {"finding_id": ..., "diff": ...}. Requires an LLM key
    (GROQ_API_KEY/LLM_API_KEY); raises a clear error otherwise (there's no
    meaningful offline fallback for diff generation -- unlike scoring,
    this isn't something a cheap heuristic can approximate)."""
    if not llm_client.have_key():
        raise RuntimeError(
            "No GROQ_API_KEY/LLM_API_KEY set -- fix generation requires a live "
            "LLM. Scoring and eval work offline; this step doesn't."
        )

    user_msg = (
        f"Finding: {finding.to_dict()}\n\n"
        f"Current source (file: {finding.file}):\n{snippet}\n\n"
        f"Produce a unified diff fixing this finding."
    )

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_msg},
    ]

    diff_text = ""
    for _ in range(MAX_FIX_ATTEMPTS):
        # RateLimitExhausted intentionally isn't caught here: retrying it burns another
        # request against the same limit, so it propagates straight to the caller.
        resp = llm_client.create_chat_completion(
            model=llm_client.FIX_MODEL,
            max_tokens=1500,
            messages=messages,
        )
        raw = (resp.choices[0].message.content or "").strip()
        raw = raw.removeprefix("```diff").removeprefix("```").removesuffix("```").strip()
        extracted = _extract_diff(raw)
        diff_text = extracted or raw
        if extracted:
            break
        # Ask the same model to retry rather than falling back to anything non-LLM.
        messages.append({"role": "assistant", "content": raw})
        messages.append({"role": "user", "content":
            "That wasn't a clean unified diff. Reply again with ONLY the diff -- no "
            "explanation, no prose, nothing before `--- a/` or after the last hunk."})

    return {"finding_id": finding.id, "diff": diff_text}


def apply_and_verify(repo_root: str, diff_text: str, test_command: Optional[list] = None) -> Dict:
    """Copies repo_root to a tmp dir, applies diff_text there with `git apply`
    (falls back to `patch` if git isn't available), and runs tests.
    Returns {"applied": bool, "tests_passed": bool | None, "log": str}.
    Never mutates repo_root.

    Both subprocess calls below pin stdin=DEVNULL deliberately: when this
    runs as one of the MCP tools (mcp_server/server.py, stdio transport),
    this whole process's own stdin is a pipe carrying the JSON-RPC protocol
    from the orchestrator. Left unredirected, a nested subprocess inherits
    that same pipe and can block reading from it -- a real deadlock we hit
    (git/pytest waiting on stdin the orchestrator won't write to until it
    gets this tool's response, which won't come until the nested process
    stops waiting). DEVNULL avoids the whole class of failure, on both
    transports."""
    result = {"applied": False, "tests_passed": None, "log": ""}

    with tempfile.TemporaryDirectory() as tmp:
        sandbox = os.path.join(tmp, "repo")
        shutil.copytree(repo_root, sandbox, ignore=shutil.ignore_patterns(".git"))

        diff_path = os.path.join(tmp, "fix.diff")
        with open(diff_path, "w") as f:
            f.write(diff_text if diff_text.endswith("\n") else diff_text + "\n")

        apply_cmd = ["git", "apply", "--reject", "--whitespace=fix", diff_path] \
            if shutil.which("git") else ["patch", "-p1", "-i", diff_path]

        proc = subprocess.run(apply_cmd, cwd=sandbox, capture_output=True, text=True,
                              stdin=subprocess.DEVNULL)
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

        test_proc = subprocess.run(cmd, cwd=sandbox, capture_output=True, text=True, timeout=300,
                                   stdin=subprocess.DEVNULL)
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
