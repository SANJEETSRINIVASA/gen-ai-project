"""
agent/scoring.py

Phase 2: impact/effort scoring. Findings are sent to an LLM in batches (up
to BATCH_SIZE per call, structured JSON output) to rate impact (1-5) and
effort (1-5) and justify it, reasoning over the deterministic signals
(complexity/line-count/churn/fan-in) rather than the raw code alone.
Findings are then ranked by impact/effort ratio for the roadmap.

Works without an API key too (score(..., offline=True)) by using a cheap
deterministic heuristic, so `main.py eval` never needs an LLM key.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import List, Dict, Optional

from analyzers.base import Finding
from analyzers import churn as churn_mod
from agent import llm_client
from rag import retrieval

BATCH_SIZE = 10  # findings per LLM call

SYSTEM_PROMPT = """You are a senior engineer triaging technical-debt findings for a refactoring roadmap.
You will be given a JSON array of findings, each with supporting signals (deterministic metrics,
fan-in, churn, and retrieved coding standards). For EACH finding, output one object with this exact
shape: {"id": "<the finding's id, copied exactly>", "impact": <int 1-5>, "effort": <int 1-5>,
"justification": "<one or two sentences>"}
Output ONLY a JSON array of these objects, one per input finding, in the same order, and nothing else.
impact: how much this debt hurts the codebase if left alone (bugs risk, blast radius, churn hot-spot).
effort: how much work fixing it will take (1 = trivial rename/extract, 5 = risky architectural change).
Be terse and concrete in each justification -- reference the actual metric numbers you were given."""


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


def _build_context(finding: Finding, repo_root: str, py_files: List[str], churn: Dict[str, int]) -> Dict:
    fan_in = retrieval.enrich_fan_in(repo_root, finding.file, py_files) if repo_root else 0
    standard = retrieval.get_standards(finding.type, repo_root=repo_root, py_files=py_files)
    commits = churn.get(finding.file, 0)
    return {
        "finding": finding.to_dict(),
        "fan_in": fan_in,
        "commit_count": commits,
        "relevant_standard": standard,
    }


def _heuristic_score(finding: Finding, repo_root: str, py_files: List[str], churn: Dict[str, int]) -> ScoredFinding:
    """Deterministic fallback used when no LLM key is set. Keeps
    `main.py eval` fully offline. Loosely mirrors what we'd expect an LLM
    to converge on given the same signals.

    `justification` is a formatted trace of exactly which rules fired below
    -- not just two bare numbers -- so the offline/no-key path is just as
    explainable as the LLM path (which always returns a justification) and
    both render uniformly in agent/roadmap.py."""
    fan_in = retrieval.enrich_fan_in(repo_root, finding.file, py_files) if repo_root else 0
    commits = churn.get(finding.file, 0)

    impact = 2
    impact_reasons: List[str] = []
    if fan_in >= 2:
        impact += 1
        impact_reasons.append(f"fan-in {fan_in} ≥ 2")
    if commits >= 3:
        impact += 1
        impact_reasons.append(f"{commits} commits ≥ 3")
    if finding.type == "high_complexity" and finding.metric.get("complexity", 0) > 20:
        impact += 1
        impact_reasons.append(f"complexity {finding.metric.get('complexity')} > 20")
    if finding.type == "missing_tests" and fan_in == 0:
        impact -= 1  # over-flagged, low fan-in -> likely a false positive, demote
        impact_reasons.append("missing_tests with 0 fan-in, likely a false positive")
    impact = max(1, min(5, impact))

    effort = 2
    effort_reasons: List[str] = []
    if finding.type == "high_complexity":
        effort += 1
        effort_reasons.append("high_complexity type")
    if finding.type == "duplication":
        effort += 1
        effort_reasons.append("duplication type")
    if finding.metric.get("lines", 0) and finding.metric["lines"] > 100:
        effort += 1
        effort_reasons.append(f"{finding.metric['lines']} lines > 100")
    if finding.type in ("missing_docstring", "unused_import", "unused_variable", "magic_number"):
        effort = 1  # near-mechanical fix (delete, or generate/extract a constant) -- overrides the above
        effort_reasons = ["mechanical type"]
    effort = max(1, min(5, effort))

    impact_trace = "; ".join(impact_reasons) if impact_reasons else "baseline, no signals fired"
    effort_trace = "; ".join(effort_reasons) if effort_reasons else "baseline, no signals fired"
    justification = f"impact {impact} ({impact_trace}); effort {effort} ({effort_trace})"

    return ScoredFinding(finding=finding, impact=impact, effort=effort, justification=justification)


def _llm_score_batch(findings: List[Finding], contexts: List[Dict]) -> List[ScoredFinding]:
    """Scores a batch (<= BATCH_SIZE) of findings in a single LLM call."""
    resp = llm_client.create_chat_completion(
        model=llm_client.SCORING_MODEL,
        max_tokens=300 * len(findings),
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": json.dumps(contexts)},
        ],
    )
    text = (resp.choices[0].message.content or "").strip()
    text = text.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    parsed = json.loads(text)
    by_id = {p["id"]: p for p in parsed}

    results = []
    for finding in findings:
        p = by_id[finding.id]  # KeyError if the model dropped/renamed an id -> caller falls back
        results.append(ScoredFinding(
            finding=finding,
            impact=int(p["impact"]),
            effort=int(p["effort"]),
            justification=p["justification"],
        ))
    return results


def score_findings(findings: List[Finding], repo_root: str = "", py_files: Optional[List[str]] = None,
                    offline: Optional[bool] = None) -> List[ScoredFinding]:
    py_files = py_files or []
    if offline is None:
        offline = not llm_client.have_key()

    churn = churn_mod.compute_churn(repo_root) if repo_root else {}

    scored = []
    if offline:
        for finding in findings:
            scored.append(_heuristic_score(finding, repo_root, py_files, churn))
    else:
        rate_limited = False
        for i in range(0, len(findings), BATCH_SIZE):
            batch = findings[i:i + BATCH_SIZE]
            contexts = [_build_context(f, repo_root, py_files, churn) for f in batch]
            if rate_limited:
                # already hit a hard quota this run -- every remaining batch would
                # fail identically, so stop calling the LLM and just heuristic-score
                for finding in batch:
                    sf = _heuristic_score(finding, repo_root, py_files, churn)
                    sf.justification += " [LLM scoring skipped: rate limit exhausted earlier this run]"
                    scored.append(sf)
                continue
            try:
                scored.extend(_llm_score_batch(batch, contexts))
            except llm_client.RateLimitExhausted as e:
                rate_limited = True
                for finding in batch:
                    sf = _heuristic_score(finding, repo_root, py_files, churn)
                    sf.justification += f" [LLM scoring failed: rate limit exhausted: {e}]"
                    scored.append(sf)
            except Exception as e:  # noqa: BLE001 -- fall back rather than crash a whole scoring pass
                for finding in batch:
                    sf = _heuristic_score(finding, repo_root, py_files, churn)
                    sf.justification += f" [LLM scoring failed: {e}]"
                    scored.append(sf)

    scored.sort(key=lambda sf: sf.ratio, reverse=True)
    return scored
