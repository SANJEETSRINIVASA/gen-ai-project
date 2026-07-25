"""
agent/roadmap.py

Renders the final Markdown refactoring roadmap from scored findings
(and, if the agent loop got that far, verified fix diffs).
"""
from __future__ import annotations

from typing import List, Dict, Optional
from agent.scoring import ScoredFinding


def _tier(impact: int, ratio: float) -> str:
    # Gate "Do now" on impact as well as ratio: effort is forced to 1 for the
    # four mechanical finding types (missing_docstring/unused_import/
    # unused_variable/magic_number -- see agent/scoring.py), which floors
    # their ratio at 2.0 regardless of how low-value the finding actually is.
    # Without this gate they'd always outrank a real, high-effort structural
    # problem (e.g. impact 4 / effort 4 = ratio 1.0) purely for being cheap.
    if impact >= 3 and ratio >= 2.0:
        return "🔥 Do now (high impact / low effort)"
    if ratio >= 1.0:
        return "📋 Plan (balanced impact/effort)"
    return "🧹 Backlog (low ratio -- nice to have)"


def generate_markdown(scored: List[ScoredFinding], fixes: Optional[Dict[str, Dict]] = None,
                       repo_name: str = "repository") -> str:
    fixes = fixes or {}
    lines = [f"# Refactoring Roadmap -- {repo_name}", ""]
    lines.append(f"Generated from {len(scored)} findings, ranked by impact/effort ratio.\n")

    tiers: Dict[str, List[ScoredFinding]] = {}
    for sf in scored:
        tiers.setdefault(_tier(sf.impact, sf.ratio), []).append(sf)

    tier_order = [
        "🔥 Do now (high impact / low effort)",
        "📋 Plan (balanced impact/effort)",
        "🧹 Backlog (low ratio -- nice to have)",
    ]

    for tier_name in tier_order:
        items = tiers.get(tier_name, [])
        if not items:
            continue
        lines.append(f"## {tier_name}\n")
        for sf in items:
            f = sf.finding
            lines.append(f"### `{f.file}:{f.line_start}-{f.line_end}` -- {f.symbol or f.type}")
            lines.append(f"- **type**: {f.type}")
            lines.append(f"- **impact/effort**: {sf.impact}/{sf.effort} (ratio {sf.ratio:.2f})")
            lines.append(f"- **why**: {f.description}")
            lines.append(f"- **scorer notes**: {sf.justification}")

            fix = fixes.get(f.id)
            if fix:
                if fix.get("error"):
                    status = f"⚠️ agent error: {fix['error']}"
                elif fix.get("tests_passed"):
                    status = "✅ tests pass"
                elif fix.get("applied"):
                    status = "⚠️ applied, tests failed"
                else:
                    status = "❌ fix did not apply"
                lines.append(f"- **proposed fix**: {status}")
                if fix.get("diff"):
                    lines.append("\n```diff")
                    lines.append(fix["diff"])
                    lines.append("```")
            lines.append("")

    return "\n".join(lines)
