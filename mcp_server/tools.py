"""
mcp_server/tools.py

Logic for the 6 MCP tools the agent uses, kept as plain testable Python
functions with no dependency on the `mcp` package itself (server.py is the
thin binding that exposes these over stdio). All file access is confined
to the repo root via `_safe_path` -- a path-traversal guard so a tool
can't be coaxed into reading/writing outside the target repo.
"""
from __future__ import annotations

import os
import re
import subprocess
from typing import List, Dict, Optional

from analyzers.base import Finding, read_findings
from rag import retrieval


class PathTraversalError(Exception):
    pass


def _safe_path(repo_root: str, rel_path: str) -> str:
    repo_root = os.path.abspath(repo_root)
    full = os.path.abspath(os.path.join(repo_root, rel_path))
    if not (full == repo_root or full.startswith(repo_root + os.sep)):
        raise PathTraversalError(f"'{rel_path}' escapes repo root")
    return full


# ---------------------------------------------------------------------
# Tool 1: read_finding
# ---------------------------------------------------------------------
def read_finding(findings_path: str, finding_id: str) -> Dict:
    findings = read_findings(findings_path)
    for f in findings:
        if f.id == finding_id:
            return f.to_dict()
    raise KeyError(f"No finding with id {finding_id}")


# ---------------------------------------------------------------------
# Tool 2: read_file_snippet
# ---------------------------------------------------------------------
def read_file_snippet(repo_root: str, rel_path: str, line_start: int, line_end: int,
                       context: int = 3, numbered: bool = True) -> str:
    """numbered=True (the tool's default, used for the model's own
    read_file_snippet calls) prefixes each line with its line number for
    human/agent-reading display. propose_fix() below deliberately passes
    numbered=False -- the diff-generation prompt must show clean source,
    or the model echoes the "NNN| " prefixes into its diff output, which
    git apply then rejects."""
    full = _safe_path(repo_root, rel_path)
    with open(full, encoding="utf-8") as f:
        lines = f.readlines()
    start = max(0, line_start - 1 - context)
    end = min(len(lines), line_end + context)
    if not numbered:
        return "".join(lines[start:end])
    prefixed = [f"{i + 1:>5}| {lines[i]}" for i in range(start, end)]
    return "".join(prefixed)


# ---------------------------------------------------------------------
# Tool 3: get_standards
# ---------------------------------------------------------------------
def get_standards(finding_type: str, repo_root: str = "", py_files: Optional[List[str]] = None) -> str:
    return retrieval.get_standards(finding_type, repo_root=repo_root, py_files=py_files or [])


# ---------------------------------------------------------------------
# Tool 4: search_codebase
# ---------------------------------------------------------------------
def search_codebase(repo_root: str, pattern: str, max_results: int = 50) -> List[Dict]:
    regex = re.compile(pattern)
    results = []
    for dirpath, dirnames, filenames in os.walk(repo_root):
        dirnames[:] = [d for d in dirnames if d not in
                        {".git", "node_modules", "__pycache__", ".venv", "venv"} and not d.startswith(".")]
        for fn in filenames:
            if not fn.endswith((".py", ".js", ".jsx", ".ts", ".tsx")):
                continue
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, repo_root)
            try:
                with open(full, encoding="utf-8", errors="ignore") as f:
                    for i, line in enumerate(f, start=1):
                        if regex.search(line):
                            results.append({"file": rel, "line": i, "text": line.rstrip()})
                            if len(results) >= max_results:
                                return results
            except OSError:
                continue
    return results


# ---------------------------------------------------------------------
# Tool 5: propose_fix
# ---------------------------------------------------------------------
def propose_fix(repo_root: str, findings_path: str, finding_id: str) -> Dict:
    """Thin wrapper around agent.fixgen -- kept here so the MCP tool surface
    is the single place the agent dispatches through."""
    from agent import fixgen  # local import: avoids mcp_server <-> agent import cycle at module load
    finding_dict = read_finding(findings_path, finding_id)
    finding = Finding.from_dict(finding_dict)
    snippet = read_file_snippet(repo_root, finding.file, finding.line_start, finding.line_end,
                                 numbered=False)
    return fixgen.propose_fix(finding, snippet, repo_root)


# ---------------------------------------------------------------------
# Tool 6: run_tests
# ---------------------------------------------------------------------
def run_tests(repo_root: str, diff_text: str) -> Dict:
    """Applies `diff_text` to a throwaway copy of repo_root and runs its
    test suite. Never touches the caller's actual tree."""
    from agent import fixgen
    return fixgen.apply_and_verify(repo_root, diff_text)


TOOL_SCHEMAS = [
    {
        "name": "read_finding",
        "description": "Look up the full record for a single finding by id.",
        "input_schema": {
            "type": "object",
            "properties": {"finding_id": {"type": "string"}},
            "required": ["finding_id"],
        },
    },
    {
        "name": "read_file_snippet",
        "description": "Read a line range (with surrounding context) from a file in the repo.",
        "input_schema": {
            "type": "object",
            "properties": {
                "rel_path": {"type": "string"},
                "line_start": {"type": "integer"},
                "line_end": {"type": "integer"},
            },
            "required": ["rel_path", "line_start", "line_end"],
        },
    },
    {
        "name": "get_standards",
        "description": "Retrieve coding-standards guidance relevant to a finding type.",
        "input_schema": {
            "type": "object",
            "properties": {"finding_type": {"type": "string"}},
            "required": ["finding_type"],
        },
    },
    {
        "name": "search_codebase",
        "description": "Regex-search the codebase for a pattern; returns matching file/line/text.",
        "input_schema": {
            "type": "object",
            "properties": {"pattern": {"type": "string"}},
            "required": ["pattern"],
        },
    },
    {
        "name": "propose_fix",
        "description": "Generate a unified-diff fix proposal for a given finding id.",
        "input_schema": {
            "type": "object",
            "properties": {"finding_id": {"type": "string"}},
            "required": ["finding_id"],
        },
    },
    {
        "name": "run_tests",
        "description": "Apply a unified diff to a throwaway copy of the repo and run its tests.",
        "input_schema": {
            "type": "object",
            "properties": {"diff_text": {"type": "string"}},
            "required": ["diff_text"],
        },
    },
]
