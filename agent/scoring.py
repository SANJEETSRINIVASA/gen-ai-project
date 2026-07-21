"""
agent/scoring.py

Phase 2: impact/effort scoring. For each Finding, asks Claude (structured
JSON output) to rate impact (1-5) and effort (1-5) and justify it,
reasoning over the deterministic signals (complexity/line-count/churn/
fan-in) rather than the raw code alone. Findings are then ranked by
impact/effort ratio for the roadmap.

Works without an API key too (score(..., offline=True)) by using a cheap
deterministic heuristic, so `main.py eval` never needs ANTHROPIC_API_KEY.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import List, Dict, Optional

from analyzers.base import Finding
from analyzers import churn as churn_mod
from rag import retrieval

SCORING_MODEL = "claude-haiku-4-5"  # cheap per-finding classification, per README

SYSTEM_PROMPT = """You are a senior engineer triaging technical-debt findings for a refactoring roadmap.
For the finding you're given, plus supporting signals (deterministic metrics, fan-in, churn, and
retrieved coding standards), output ONLY a JSON object with this exact shape and nothing else:
{"impact": <int 1-5>, "effort": <int 1-5>, "justification": "<one or two sentences>"}
impact: how much this debt hurts the codebase if left alone (bugs risk, blast radius, churn hot-spot).
effort: how much work fixing it will take (1 = trivial rename/extract, 5 = risky architectural change).
Be terse and concrete in the justification -- reference the actual metric numbers you were given."""


@dataclass
class ScoredFinding:
    finding: Finding
    impact: int
    effort: int
    justification: str

    @property
    def ratio(self) -> float:
        return self.impact / max(self.effort, 1)

    def to_dict(self) -> Dict:
        d = self.finding.to_dict()
        d.update({"impact": self.impact, "effort": self.effort,
                   "justification": self.justification, "ratio": round(self.ratio, 2)})
        return d


def _build_context(finding: Finding, repo_root: str, py_files: List[str], churn: Dict[str, int]) -> str:
    fan_in = retrieval.enrich_fan_in(repo_root, finding.file, py_files) if repo_root else 0
    standard = retrieval.get_standards(finding.type, repo_root=repo_root, py_files=py_files)
    commits = churn.get(finding.file, 0)
    return json.dumps({
        "finding": finding.to_dict(),
        "fan_in": fan_in,
        "commit_count": commits,
        "relevant_standard": standard,
    })


def _heuristic_score(finding: Finding, repo_root: str, py_files: List[str], churn: Dict[str, int]) -> ScoredFinding:
    """Deterministic fallback used when no ANTHROPIC_API_KEY is set. Keeps
    `main.py eval` fully offline. Loosely mirrors what we'd expect an LLM
    to converge on given the same signals."""
    fan_in = retrieval.enrich_fan_in(repo_root, finding.file, py_files) if repo_root else 0
    commits = churn.get(finding.file, 0)

    impact = 2
    if fan_in >= 2:
        impact += 1
    if commits >= 3:
        impact += 1
    if finding.type == "high_complexity" and finding.metric.get("complexity", 0) > 20:
        impact += 1
    if finding.type == "missing_tests" and fan_in == 0:
        impact -= 1  # over-flagged, low fan-in -> likely a false positive, demote
    impact = max(1, min(5, impact))

    effort = 2
    if finding.type == "high_complexity":
        effort += 1
    if finding.type == "duplication":
        effort += 1
    if finding.metric.get("lines", 0) and finding.metric["lines"] > 100:
        effort += 1
    effort = max(1, min(5, effort))

    justification = (
        f"heuristic (offline): fan_in={fan_in}, commits={commits}, "
        f"metric={finding.metric}"
    )
    return ScoredFinding(finding=finding, impact=impact, effort=effort, justification=justification)


def _llm_score(finding: Finding, context_json: str) -> ScoredFinding:
    import anthropic
    client = anthropic.Anthropic()
    resp = client.messages.create(
        model=SCORING_MODEL,
        max_tokens=300,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": context_json}],
    )
    text = "".join(b.text for b in resp.content if b.type == "text").strip()
    text = text.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    parsed = json.loads(text)
    return ScoredFinding(
        finding=finding,
        impact=int(parsed["impact"]),
        effort=int(parsed["effort"]),
        justification=parsed["justification"],
    )


def score_findings(findings: List[Finding], repo_root: str = "", py_files: Optional[List[str]] = None,
                    offline: Optional[bool] = None) -> List[ScoredFinding]:
    py_files = py_files or []
    if offline is None:
        offline = not bool(os.environ.get("ANTHROPIC_API_KEY"))

    churn = churn_mod.compute_churn(repo_root) if repo_root else {}

    scored = []
    for finding in findings:
        if offline:
            scored.append(_heuristic_score(finding, repo_root, py_files, churn))
        else:
            context = _build_context(finding, repo_root, py_files, churn)
            try:
                scored.append(_llm_score(finding, context))
            except Exception as e:  # noqa: BLE001 -- fall back rather than crash a whole scoring pass
                sf = _heuristic_score(finding, repo_root, py_files, churn)
                sf.justification += f" [LLM scoring failed: {e}]"
                scored.append(sf)

    scored.sort(key=lambda sf: sf.ratio, reverse=True)
    return scored
