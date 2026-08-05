# Code Debt Collector

An explainable **multi-agent** LLM system that scans a codebase, detects
technical debt (long functions, duplication, high complexity, missing tests,
dead code, long parameter lists, missing docstrings, unused imports/variables,
magic numbers), prioritizes findings by an impact / effort ratio using
multi-step LLM reasoning over deterministic signals, routes each finding to a
**specialist agent** that proposes and self-verifies a fix, has an
**independent reviewer** judge the result, and emits a Markdown refactoring
roadmap that explains *what* changed, *who* decided it, and *why*.

- See `DETECTION_RULES.md` for the exact rule behind every finding type.
- See `ARCHITECTURE.md` for the multi-agent design (agents, routing, the
  decision trace).
- See `ONBOARDING.md` for the honest "what's actually verified" state.

Polyglot: Python + JavaScript/TypeScript (analyzers walk both; duplication
detection via `jscpd` is polyglot by construction).

> **Note on repo layout**: this directory (`gen-ai-project/`) is the real,
> live project root. `code-debt-collector/` at the repo root is a **stale,
> pre-Groq-migration duplicate** running old Anthropic-based code — it is not
> used by anything and should be ignored.

## How it maps to the course components

| Component        | Where |
|-------------------|-------|
| Prompt engineering | `agent/scoring.py` — structured-output prompts that score + justify |
| RAG               | `rag/` — code chunks + coding standards embedded (Voyage) in Chroma; used for fan-in and to ground severity |
| MCP               | `mcp_server/server.py` — standalone MCP stdio server exposing all 6 analysis tools. `main.py run --transport mcp` spawns it and drives the agent loop's tool calls over a real MCP stdio session; `--transport in-process` (the default) dispatches the same tools as in-process function calls, with a session-level fallback to it if MCP can't spawn/initialize |
| Agentic LLM       | `agent/orchestrator.py` — a coordinator routes findings to specialist agents that drive a tool-use loop and self-verify fixes |
| Multi-agent       | `agent/specialists.py` (Refactoring + Documentation agents) + `agent/reviewer.py` (independent quality gate), coordinated in `agent/orchestrator.py` |
| "and more"        | impact/effort scoring, fix verification via `run_tests`, and `eval/` precision/recall against planted debt |

Models: any OpenAI-compatible tool-calling endpoint via `agent/llm_client.py`
— defaults to Groq's hosted `llama-3.1-8b-instant` for every call site (scoring,
fix generation, specialists, reviewer); override `LLM_BASE_URL`/`LLM_*_MODEL`
to point at a different provider, or a different model per call site. Calls are
client-side paced (`LLM_MIN_INTERVAL_SECONDS`) and a 429 is surfaced as a typed
`RateLimitExhausted` that hard-stops the run cleanly (including mid-retry)
instead of retrying into an exhausted quota. Embeddings: **Voyage `voyage-code-3`** — the reasoning LLM has
no embeddings API of its own, so this is a deliberate two-provider split (Voyage
embeds, the LLM reasons).

## The agents

| Agent | Role |
|-------|------|
| **Coordinator** (`agent/orchestrator.py`) | Routes each finding to a specialist, records the routing reason, runs the reviewer, assembles the trace |
| **RefactoringAgent** (`agent/specialists.py`) | Behaviour-preserving structural fixes: `long_function`, `high_complexity`, `duplication`, `long_parameter_list`, `dead_code`, `magic_number`, `unused_import`, `unused_variable` |
| **DocumentationAgent** (`agent/specialists.py`) | Adds docstrings for `missing_docstring`; never changes executable code |
| **ReviewerAgent** (`agent/reviewer.py`) | Independent quality gate: approve / revise / reject + rationale (did *not* write the fix). A `reject`/`revise` earns the fix ONE capped retry (`MAX_REVIEW_RETRIES = 1` in `agent/orchestrator.py`), fed the rationale as extra context; the retry is never itself re-reviewed and only replaces the original if its tests pass |
| **Verifier** (tool, `agent/fixgen.py`) | Applies the fix to a throwaway repo copy and runs the tests — never touches your tree |

`--strategy single` falls back to the original one-generalist-agent loop and
produces a byte-for-byte-identical roadmap — a clean before/after baseline.

## Layout

```
analyzers/   Phase 1  deterministic signals (complexity, long-function,
                       dead code, missing tests, jscpd duplication, git churn,
                       long parameter lists, missing docstrings, ruff
                       unused-import/-variable, magic numbers)
rag/         Phase 3  Voyage + Chroma index and retrieval (+ static fallback)
mcp_server/  Phase 4  local MCP tool server (6 tools)
agent/       Phase 5  coordinator, specialists, reviewer, scoring, fixgen, roadmap
eval/        planted-debt sample repo + ground truth + precision/recall
main.py      CLI: scan | score | run | eval
```

## Setup

```bash
pip install -e .
npm i -g jscpd              # optional: enables duplication detection (Python + JS/TS)
cp .env.example .env        # add GROQ_API_KEY (+ optional VOYAGE_API_KEY)
bash eval/seed_history.sh    # give the sample repo realistic git churn
```

The key goes in **`.env`** (which `main.py` loads via `python-dotenv` and which
`.gitignore` excludes) — `.env.example` is only a committed template and is
never read at runtime.

Nothing above is strictly required to try the tool: `analyzers/complexity.py`
falls back to a small ast-based cyclomatic-complexity counter if `radon` isn't
installed, `analyzers/duplication.py` contributes zero findings if `jscpd`
isn't on PATH, `analyzers/unused_code.py` similarly no-ops without `ruff`,
`analyzers/churn.py` no-ops without a `.git` dir, `rag/retrieval.py` falls back
to a static standards table without `VOYAGE_API_KEY`, and `agent/scoring.py`
falls back to a deterministic heuristic scorer without an LLM key. Only fix
generation (`main.py run`) hard-requires a live LLM (`GROQ_API_KEY` by default)
— there's no meaningful offline stand-in for generating a diff.

## Run

```bash
python main.py scan                 # Phase 1: raw findings as JSON
python main.py score                # add LLM (or offline heuristic) impact/effort scores
python main.py run -o roadmap.md    # full multi-agent pass -> roadmap
python main.py eval                 # precision/recall vs. planted debt (no API key needed)
```

`run` flags:

```bash
python main.py run --strategy multi     # default: route to specialists + reviewer + explain
python main.py run --strategy single    # original single generalist agent (identical baseline)
python main.py run --transport mcp      # drive tools over a real MCP stdio subprocess
python main.py run --no-fixes           # score + roadmap only, skip fix generation
python main.py run --top-n 10           # cap how many findings get resolved (rate-limit throttle)
```

**Model configuration** (all default to Groq `llama-3.1-8b-instant`):
`LLM_SCORING_MODEL` (scoring), `LLM_FIX_MODEL` (`propose_fix`), `LLM_ORCH_MODEL`
(specialists), `LLM_REVIEW_MODEL` (ReviewerAgent). Pointing `LLM_REVIEW_MODEL`
at a **stronger** model makes the reviewer a sharper critic than the author —
recommended, since an independent, more capable reviewer best catches the
small-model failure mode (introducing a name it never defines).

## Explainability

Every finding in the roadmap carries a full decision trace:

| Layer | Question answered | Source |
|-------|-------------------|--------|
| `why` | Why was this flagged? | analyzer `description` |
| `scorer notes` | Why this priority? | `agent/scoring.py` justification (LLM or rule-fired heuristic trace) |
| `handled by` + reason | Who fixed it, and why them? | `agent/specialists.route` |
| `proposed fix` status | Did it apply? Did tests pass? | `run_tests` / `apply_and_verify` |
| `reviewer verdict` | Was the change actually good? A `reject` withholds the diff and drops the fix from the verified count; docstring fixes skip review (no behaviour to judge) | `agent/reviewer.py` |
| `retry` (if present) | Did a `reject`/`revise` verdict earn this finding its one retry, and what happened? | `agent/orchestrator.py` (`_merge_retry`) |

The roadmap opens with an **Agents** summary (findings handled/verified per
specialist) and a one-line reviewer tally. Under `--strategy single` these tags
are omitted, so the roadmap matches the original single-agent output exactly.

## Current eval (no jscpd/git installed; ruff installed; LLM scoring not required)

```
type                    P      R     F1   (tp/fp/fn)
long_function        1.00   1.00   1.00  (1/0/0)
high_complexity       1.00   1.00   1.00  (1/0/0)
duplication           0.00   0.00   0.00  (0/0/2)   <- needs jscpd
missing_tests         0.25   1.00   0.40  (1/3/0)   <- heuristic over-flags by design
dead_code             0.50   1.00   0.67  (1/1/0)
long_parameter_list   1.00   1.00   1.00  (1/0/0)
missing_docstring     1.00   1.00   1.00  (1/0/0)
unused_import         1.00   1.00   1.00  (1/0/0)
unused_variable       1.00   1.00   1.00  (1/0/0)
magic_number          0.33   1.00   0.50  (1/2/0)
OVERALL               0.60   0.82   0.69  (9/6/2)
```

Recall rises once `jscpd` is installed (duplication) and a git history exists
(`bash eval/seed_history.sh`, for the churn signal). The `dead_code`,
`missing_tests`, and `magic_number` precision dips are expected and documented
in `DETECTION_RULES.md`; impact scoring demotes those false positives later
using fan-in/churn context the heuristic alone doesn't have.

## Testing notes

Built and verified in an offline sandbox (no network access): `main.py scan`,
`main.py score` (heuristic path), `main.py run --no-fixes` (roadmap generation),
`main.py eval`, and all 6 `mcp_server/tools.py` functions (including the
path-traversal guard) run with zero external dependencies installed.
`agent/fixgen.py`, the live specialist/reviewer tool loops, `rag/index.py`'s
Voyage/Chroma path, and `mcp_server/server.py`'s stdio transport require API
keys and/or the `mcp`/`voyageai`/`chromadb` packages — wire up a key
(`GROQ_API_KEY` by default) and `pip install -e .` to exercise those paths.
</content>
