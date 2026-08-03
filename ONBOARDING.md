# Onboarding — Code Debt Collector

> ⚠️ **Ignore `code-debt-collector/`** — it is a **STALE, pre-Groq-migration
> duplicate** of the whole project running the **OLD Anthropic-based code**.
> It is **NOT the live codebase** and is **not used by anything** (verified:
> no import or path reference from live code touches it). The real project
> root is **this directory** (`gen-ai-project/`, where this file lives).
> Left in intentionally, not an oversight — do not run or edit it.

This is a handoff doc for anyone picking up this project after this round of
work (branch `fix-c-structured-edits`, on top of `feature/mcp-transport-and-fixes`
and `main`). It covers what's implemented, what's actually verified working,
what's still rough, and how to try the tool yourself in five minutes.

For the exact detection rule behind every finding type, see `DETECTION_RULES.md`.
For the general project pitch and course-component mapping, see `README.md`.
This doc is the "what's the real state of things" layer between the two.

## Quick start (5 minutes)

```bash
pip install -e .
cp .env.example .env        # add GROQ_API_KEY -- free at console.groq.com
```

Then, from `gen-ai-project/`:

```bash
python main.py scan --repo addition          # deterministic findings, no key needed
python main.py eval                          # precision/recall vs. planted debt, no key needed
python main.py score --repo addition         # LLM impact/effort scoring (needs the key)
python main.py run --repo addition -o roadmap.md --transport mcp   # full agentic pass
```

`--transport mcp` vs `--transport in-process` (default) only changes *how* the
agent's tool calls are executed (real MCP stdio subprocess vs. direct in-process
function calls) — not what it does. See `DETECTION_RULES.md`'s "Tool-execution
transport" section for the full explanation.

## What the `addition/` folder is for

It's a **hand-built demo target codebase** — not part of the tool itself, not a
test fixture for `main.py eval` (that's `eval/sample_repo`, which is graded
against `eval/ground_truth.json`). `addition/` exists purely so you have
something richer than the tiny `eval/sample_repo` to point the scanner at and
see real, varied output without needing your own project.

```
addition/
  src/
    float_add.py     add_floats (clean) + add_floats_with_rounding (long, complex,
                     many params) + legacy_float_sum (dead code)
    decimal_add.py   same shape, decimal arithmetic
    int_add.py       same shape, integer overflow handling
    mixed_ops.py      ties the three above together; process_transaction is
                     itself long/complex and (harmlessly) flagged dead_code
                     since nothing outside the repo calls it -- a good example
                     of dead_code's known false-positive limitation
  tests/
    test_float_add.py   covers add_floats only, deliberately leaving the rest
                        of the codebase under-tested
```

It currently trips **7 of the 10 finding types** (`dead_code`, `high_complexity`,
`long_function`, `long_parameter_list`, `magic_number`, `missing_docstring`,
`missing_tests` — last verified: 74 findings). It doesn't trigger
`unused_import`/`unused_variable` (no planted example) or `duplication`
(needs `jscpd` installed, `npm i -g jscpd`).

**How to run it**: exactly like any other target repo —
`python main.py scan --repo addition`, `... score --repo addition`,
`... run --repo addition -o addition_roadmap.md`. Nothing addition-specific
about the commands; it's just a `--repo` argument.

## What's implemented, this round and before

- **Provider migration**: Anthropic/Claude → any OpenAI-compatible endpoint
  (`agent/llm_client.py`), defaulting to Groq's free-tier Llama models. Batched
  scoring, client-side rate-limit pacing, typed `RateLimitExhausted` handling
  that stops cleanly instead of retrying into an exhausted quota.
- **5 new analyzers** (`long_parameter_list`, `missing_docstring`,
  `unused_import`, `unused_variable`, `magic_number`) — all deterministic, all
  with planted eval fixtures and ground truth entries.
- **Roadmap tier-gating fix**: "Do now" now requires `impact >= 3 AND ratio >=
  2.0`, not ratio alone — mechanical low-impact findings no longer
  automatically crowd out real structural debt.
- **Explainable offline heuristic scorer**: justification is now a formatted
  trace of which rules fired, not two bare numbers.
- **MCP stdio transport** (`--transport mcp`): the agent's 6 tools can now
  genuinely cross a subprocess/MCP-protocol boundary (spawns
  `mcp_server/server.py`), with a verified session-level fallback to
  in-process if the transport can't spawn/initialize, and per-tool-call
  latency instrumentation.
- **Fix-generation redesign** (the part that took the most iteration): the
  model no longer hand-authors unified diffs. It returns a structured
  `{"edits": [{"old_str", "new_str"}]}` (str_replace semantics); the diff is
  built deterministically with `difflib.unified_diff()`. `run_tests` no
  longer receives diff text as an argument either — it takes a `finding_id`
  and looks the diff up from a server-side cache populated by `propose_fix`
  — this eliminated a real failure mode where the model corrupted the diff's
  JSON escaping when copying it into a second tool call.

## What's actually working (verified, not assumed)

- `main.py scan` / `main.py eval` — 100% deterministic, fully verified,
  reproducible. This is the most solid part of the project.
- `main.py score` — both LLM (Groq, batched) and offline heuristic paths
  verified live.
- `main.py run` — **the full pipeline mechanics are solid on both
  transports**: diffs are always syntactically valid, always apply cleanly
  when the model's content is correct, tests are correctly detected and run
  (including from a `tests/` subdirectory), Windows line-ending handling is
  correct. Confirmed via a live smoke-test batch: 9/9 completed runs across
  both transports had zero infrastructure failures (no corrupt patches, no
  invalid paths, no undetected test suites) — every non-pass was a genuine,
  inspectable model content mistake (e.g. renaming to an undefined name).

## Verification notes (latest run)

- **Regression tests**: `pytest -q tests/test_structured_llm.py` → 2 passed.
- **Eval benchmark**: `python main.py eval` → overall P/R/F1 `0.77/0.91/0.83`.
- **Call-budget / coordination changes**: structured JSON helpers are now used by scoring, reviewing, fix generation, and the new verification/planning helpers; reviewer self-consistency and planner/retry hooks are wired into the orchestrator, and reviewer logs are written to `.code_debt/review_log.jsonl`.

## What still needs work

- **Fix-resolution success rate is low** (~1 in 9 in live testing) — this is
  a `llama-3.1-8b-instant` content-quality ceiling (it doesn't reliably
  define a name it introduces), not an infrastructure bug. Every mechanical
  failure mode found during development (line-number leaks, wrong hunk
  headers, hallucinated context, JSON escaping corruption, Windows CRLF
  corruption, missing test detection) has been individually root-caused and
  fixed. What's left is model judgment, which needs either a stronger model
  for `LLM_FIX_MODEL`/`LLM_ORCH_MODEL`, better prompting/few-shot examples,
  or acceptance that this is a demo of the *architecture*, not a
  production-grade auto-fixer.
- **`duplication` needs `jscpd`** (`npm i -g jscpd`) — recall is 0 without it,
  by design (documented degrade-gracefully behavior).
- **No automated tests for the fix pipeline itself** — `apply_and_verify`,
  `propose_fix`, and the orchestrator loop were all verified via live manual
  smoke tests this round, not a checked-in pytest suite. Worth adding if this
  keeps evolving.
- **`code-debt-collector/`** — see the warning at the top of this doc. It's
  tracked in git history and was left in place deliberately (an explicit
  decision, not an oversight).
- **No clean transport-latency benchmark**: every live comparison run so far
  got confounded by real Groq rate-limit retries. The per-tool-call numbers
  logged (`[transport] ... called Nx, mean X.XXXs`) are directionally useful
  but not a clean apples-to-apples overhead measurement.

## Where to look for more detail

- `DETECTION_RULES.md` — the exact rule/threshold behind every finding type,
  the scoring formulas (LLM and heuristic), and the transport/fix-generation
  architecture with the specific bugs found and fixed.
- `README.md` — project pitch, course-component mapping, setup instructions.
