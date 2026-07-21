"""
agent/orchestrator.py

Phase 5: the agentic loop. Claude (Opus 4.8) is given the 6 MCP tools
(schemas from mcp_server/tools.py) and, for each top-ranked finding, is
free to call read_finding / read_file_snippet / get_standards /
search_codebase / propose_fix / run_tests in whatever order it wants,
self-verifying its own fix before moving on, until it either confirms a
passing fix or gives up and reports why.

Tool execution here dispatches in-process into mcp_server/tools.py
(same functions the stdio server in mcp_server/server.py exposes) --
swap `_execute_tool` for a real MCP stdio client session if you want the
literal subprocess-over-stdio transport instead of an in-process call;
the tool contracts (schemas + semantics) are identical either way.
"""
from __future__ import annotations

import json
import os
from typing import Dict, List, Optional

from analyzers.base import Finding, write_findings
from analyzers.scan import scan, _walk_files, PY_EXTS
from agent.scoring import score_findings, ScoredFinding
from agent import roadmap as roadmap_mod
from mcp_server import tools as mcp_tools

ORCH_MODEL = "claude-opus-4-8"
MAX_TOOL_TURNS = 8

AGENT_SYSTEM_PROMPT = """You are an autonomous refactoring agent. You've been given one technical-debt
finding to resolve. You have tools to inspect the finding, read the surrounding code, retrieve coding
standards, search the codebase for related usages, propose a unified-diff fix, and run the test suite
against that fix in a sandbox.

Work the tools in whatever order makes sense, but always call `propose_fix` before `run_tests`, and
always call `run_tests` to self-verify before concluding. If tests fail, you may call `propose_fix`
again with what you learned (mention the failure in your next message) up to a couple of times.
When you're done, reply with a final plain-text summary (no more tool calls) starting with either
"RESOLVED:" or "UNRESOLVED:" followed by one sentence explaining the outcome."""


def _execute_tool(repo_root: str, findings_path: str, name: str, tool_input: Dict):
    if name == "read_finding":
        return mcp_tools.read_finding(findings_path, tool_input["finding_id"])
    if name == "read_file_snippet":
        return mcp_tools.read_file_snippet(
            repo_root, tool_input["rel_path"], tool_input["line_start"], tool_input["line_end"]
        )
    if name == "get_standards":
        return mcp_tools.get_standards(tool_input["finding_type"], repo_root=repo_root)
    if name == "search_codebase":
        return mcp_tools.search_codebase(repo_root, tool_input["pattern"])
    if name == "propose_fix":
        return mcp_tools.propose_fix(repo_root, findings_path, tool_input["finding_id"])
    if name == "run_tests":
        return mcp_tools.run_tests(repo_root, tool_input["diff_text"])
    raise ValueError(f"Unknown tool: {name}")


def resolve_finding(repo_root: str, findings_path: str, sf: ScoredFinding) -> Dict:
    """Drives one finding through the agent loop. Returns a fix-result dict
    suitable for agent/roadmap.py, e.g. {"applied": True, "tests_passed": True, "diff": "..."}."""
    import anthropic
    client = anthropic.Anthropic()

    messages = [{
        "role": "user",
        "content": f"Resolve this finding: {json.dumps(sf.finding.to_dict())}",
    }]
    last_fix_result: Dict = {"applied": False, "tests_passed": None, "diff": None}

    for _ in range(MAX_TOOL_TURNS):
        resp = client.messages.create(
            model=ORCH_MODEL,
            max_tokens=2000,
            system=AGENT_SYSTEM_PROMPT,
            tools=mcp_tools.TOOL_SCHEMAS,
            messages=messages,
        )
        messages.append({"role": "assistant", "content": resp.content})

        if resp.stop_reason != "tool_use":
            break  # model produced its final RESOLVED/UNRESOLVED summary

        tool_results = []
        for block in resp.content:
            if block.type != "tool_use":
                continue
            try:
                result = _execute_tool(repo_root, findings_path, block.name, block.input)
                if block.name == "propose_fix":
                    last_fix_result["diff"] = result.get("diff")
                if block.name == "run_tests":
                    last_fix_result["applied"] = result.get("applied", False)
                    last_fix_result["tests_passed"] = result.get("tests_passed")
                content = json.dumps(result) if not isinstance(result, str) else result
            except Exception as e:  # noqa: BLE001 -- surface the error to the model, don't crash the loop
                content = json.dumps({"error": str(e)})
            tool_results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": content,
            })
        messages.append({"role": "user", "content": tool_results})

    return last_fix_result


def run(repo_root: str, out_path: str = "roadmap.md", top_n: int = 10,
        attempt_fixes: bool = True) -> str:
    """Full agentic pass: scan -> score -> (optionally) resolve top_n findings
    -> emit roadmap. Returns the roadmap markdown (also written to out_path)."""
    repo_root = os.path.abspath(repo_root)
    findings = scan(repo_root)

    debt_dir = os.path.join(repo_root, ".code_debt")
    os.makedirs(debt_dir, exist_ok=True)
    findings_path = os.path.join(debt_dir, "findings.json")
    write_findings(findings, findings_path)

    py_files = _walk_files(repo_root, PY_EXTS)
    scored = score_findings(findings, repo_root=repo_root, py_files=py_files)

    fixes: Dict[str, Dict] = {}
    have_key = bool(os.environ.get("ANTHROPIC_API_KEY"))
    if attempt_fixes and have_key:
        for sf in scored[:top_n]:
            fixes[sf.finding.id] = resolve_finding(repo_root, findings_path, sf)

    md = roadmap_mod.generate_markdown(scored, fixes, repo_name=os.path.basename(repo_root))
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(md)
    return md
