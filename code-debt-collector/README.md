# Code Debt Collector

An agentic LLM system that scans a codebase, detects technical debt (long
functions, duplication, high complexity, missing tests, dead code),
prioritizes findings by an impact / effort ratio using multi-step LLM
reasoning over deterministic signals, proposes refactoring fixes as unified
diffs, and emits a Markdown refactoring roadmap.

Polyglot: Python + JavaScript/TypeScript (analyzers walk both; duplication
detection via `jscpd` is polyglot by construction).

## How it maps to the course components

| Component        | Where |
|-------------------|-------|
| Prompt engineering | `agent/scoring.py` — structured-output prompts that score + justify |
| RAG               | `rag/` — code chunks + coding standards embedded (Voyage) in Chroma; used for fan-in and to ground severity |
| MCP               | `mcp_server/server.py` — local MCP server exposing the analysis tools; agent connects via the SDK tool runner |
| Agentic LLM       | `agent/orchestrator.py` — Claude (Opus 4.8) drives the tool-use loop and self-verifies fixes |
| "and more"        | impact/effort scoring, fix verification via `run_tests`, and `eval/` precision/recall against planted debt |

Models: **Opus 4.8** (`claude-opus-4-8`) for the agent loop and fix
generation; **Haiku 4.5** (`claude-haiku-4-5`) for cheap per-finding
classification. Embeddings: **Voyage `voyage-code-3`** — Anthropic has no
embeddings API, so this is a deliberate two-provider split (Voyage embeds,
Claude reasons).

## Layout

```
analyzers/   Phase 1  deterministic signals (complexity, long-function,
                       dead code, missing tests, jscpd duplication, git churn)
rag/         Phase 3  Voyage + Chroma index and retrieval (+ static fallback)
mcp_server/  Phase 4  local MCP tool server (6 tools)
agent/       Phase 5  orchestrator, scoring, fixgen, roadmap
eval/        planted-debt sample repo + ground truth + precision/recall
main.py      CLI: scan | score | run | eval
```

## Setup

```bash
pip install -e .
npm i -g jscpd              # optional: enables duplication detection (Python + JS/TS)
cp .env.example .env        # add ANTHROPIC_API_KEY (+ optional VOYAGE_API_KEY)
bash eval/seed_history.sh    # give the sample repo realistic git churn
```

Nothing above is strictly required to try the tool: `analyzers/complexity.py`
falls back to a small ast-based cyclomatic-complexity counter if `radon`
isn't installed, `analyzers/duplication.py` just contributes zero findings
if `jscpd` isn't on PATH, `analyzers/churn.py` no-ops without a `.git` dir,
`rag/retrieval.py` falls back to a static standards table without
`VOYAGE_API_KEY`, and `agent/scoring.py` falls back to a deterministic
heuristic scorer without `ANTHROPIC_API_KEY`. Only `agent/fixgen.py` (fix
generation, via `main.py run`) hard-requires the Anthropic API — there's no
meaningful offline stand-in for generating a diff.

## Run

```bash
python main.py scan                 # Phase 1: raw findings as JSON
python main.py score                # add LLM (or offline heuristic) impact/effort scores
python main.py run -o roadmap.md    # full agentic pass -> roadmap
python main.py eval                 # precision/recall vs. planted debt (no API key needed)
```

## Build order / status

- ✅ **Phase 1** `analyzers/` — `scan` produces real findings (complexity,
  long function, missing tests, dead code; duplication needs `jscpd`,
  churn needs `git`). Degrades gracefully when external tools are absent.
- ✅ **Phase 2** `agent/scoring.py` — impact/effort scoring via structured
  outputs, reasoning over the deterministic signals. (`python main.py score`)
- ✅ **Phase 3** `rag/` — Voyage+Chroma index; `get_standards` retrieval
  feeds the scorer, `enrich_fan_in` adds real fan-in signal. Imports
  lazily; `score --no-rag` or a missing `VOYAGE_API_KEY` falls back to
  static standards.
- ✅ **Phase 4** `mcp_server/` — local MCP server exposing 6 tools. Logic
  lives in `mcp_server/tools.py` (no `mcp` dep, testable); `server.py` is
  the thin binding. File access is confined to the repo root
  (path-traversal guard).
- ✅ **Phase 5** — agentic loop + fixes + eval:
  - `agent/orchestrator.py` — Claude (Opus 4.8) drives the 6 MCP tools via
    the SDK tool-use loop, self-verifies fixes with `run_tests`, emits the
    roadmap.
  - `agent/fixgen.py` — proposes fixes as unified diffs; `apply_and_verify`
    applies them to a throwaway repo copy and runs tests (never touches
    your tree).
  - `eval/score_pipeline.py` — precision/recall/F1 vs. `ground_truth.json`
    (`python main.py eval`, no API key needed).

The `Finding` schema (`analyzers/base.py`) is the stable contract
everything depends on.

## Current eval (no jscpd/git installed; LLM scoring not required)

```
type                 P      R     F1   (tp/fp/fn)
dead_code          0.50   1.00   0.67  (1/1/0)
duplication        0.00   0.00   0.00  (0/0/2)   <- needs jscpd
high_complexity    1.00   1.00   1.00  (1/0/0)
long_function      1.00   1.00   1.00  (1/0/0)
missing_tests      0.25   1.00   0.40  (1/3/0)   <- heuristic over-flags by design
OVERALL            0.50   0.67   0.57  (4/4/2)
```

Recall rises once `jscpd` is installed (duplication) and a git history
exists (`bash eval/seed_history.sh`, for the churn signal used in
scoring); the `dead_code` and `missing_tests` precision dips are expected
— `dead_code`'s one false positive (`pricing.format_price`) is a real,
if unplanted, unreferenced function, and `missing_tests`'s over-flagging
is intentional (the heuristic can't see indirect coverage; impact scoring
demotes the false positives later using fan-in/churn context the
heuristic alone doesn't have).

## Testing notes

This was built and verified in an offline sandbox (no network access):
`main.py scan`, `main.py score` (heuristic path), `main.py run --no-fixes`
(roadmap generation), `main.py eval`, and all 6 `mcp_server/tools.py`
functions (including the path-traversal guard) were exercised directly and
work with zero external dependencies installed. `agent/fixgen.py`,
`agent/orchestrator.py`'s live tool-use loop, `rag/index.py`'s Voyage/Chroma
path, and `mcp_server/server.py`'s stdio transport require API keys and/or
the `mcp`/`voyageai`/`chromadb` packages and were reviewed but not
live-tested — wire up a key and `pip install -e .` to exercise those paths.
