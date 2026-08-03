# How Code Debt Collector decides what's "debt"

This documents exactly what each pipeline stage does and the precise rule
each finding type is based on -- so you can check the tool's output against
the actual logic rather than trusting it as a black box.

## Pipeline overview

This project numbers its build phases 1-5 (that's what `agent/orchestrator.py`'s
own module docstring means by "Phase 5", what `analyzers/scan.py`'s means by
"Phase 1", and what README.md's "Build order / status" section uses too) --
the table below uses that same numbering, not a separate CLI-command count.

| Phase | Name | Command | Deterministic or LLM? |
|---|---|---|---|
| 1 | Scan | `main.py scan` | **100% deterministic.** AST parsing, regex, and external CLI tools (`radon`, `jscpd`, `ruff`, `git`). No API calls, no model, fully reproducible. |
| 2 | Score | `main.py score` | **LLM if a key is set** (Groq, batched — see `agent/scoring.py`), **deterministic heuristic otherwise** (exact rules below). |
| 3 | RAG support | *(no standalone command — used inside `score`; disable with `--no-rag`)* | Infrastructure, not itself an LLM reasoning call. Voyage *embeds* if configured; otherwise a static lookup table + plain-text fan-in grep — see `rag/`. |
| 4 | MCP tool server | *(no standalone command in `main.py`; runnable directly via `python -m mcp_server.server --repo-root ...`, or spawned automatically by `run --transport mcp`)* | Infrastructure — exposes the 6 tools `run`'s agent loop can call. Makes no LLM calls itself. |
| 5 | Run (agentic) | `main.py run` | **Agentic** (`agent/orchestrator.py`) — the model is given all 6 tools and drives a multi-turn loop (up to `MAX_TOOL_TURNS = 8`) to read code, propose a fix diff, and self-verify with tests. No offline mode; requires a key. Tool execution crosses a real MCP stdio transport with `--transport mcp`, or dispatches in-process (default) — see the "Run" section below. |
| — | Eval | `main.py eval` | Deterministic — compares `scan` output (Phase 1) to a planted ground truth, no LLM involved. |

Everything below the "Scan" row of the table is what produced the finding
table you've been looking at. The rest (Score/Run) is documented at the
bottom for completeness, since you'll hit it next.

## Scan: detection rules (all in `analyzers/`)

### `high_complexity` — `analyzers/complexity.py`
- Uses `radon`'s cyclomatic-complexity counter if installed; otherwise a
  built-in AST-based counter (same formula, no external dependency).
- **Rule**: complexity = `1 + number of decision points` in the function
  body. Decision points counted: `if`, `for`, `while`, `try`/`except`,
  `with`, comprehensions, and each extra operand in a boolean `and`/`or`
  chain.
- **Threshold**: flagged if `complexity > 10`.

### `long_function` — `analyzers/long_function.py`
- Pure AST, no external dependency.
- **Rule**: `length = end_lineno - lineno + 1` for every `def`/`async def`.
- **Threshold**: flagged if `length > 50` lines.

### `dead_code` — `analyzers/dead_code.py`
- Pure AST + regex text search, no external dependency.
- **Rule**: collects every module-level function/class name (skips names
  starting with `_`, `main`, and anything decorated with
  `@fixture`/`@app`/`@command`/`@route`/`@task`). For each name, regex
  word-boundary searches every other line in every other file in the repo
  (and the rest of its own file, outside its own definition).
- **Threshold**: flagged if the name is referenced **zero** times anywhere
  else in the repo.
- **Known limitation**: this is purely textual — it can't see that a
  function is an intended entry point called from outside the scanned
  repo (e.g. a CLI, another project, `__main__`), so those get flagged
  too. That's a deliberate simplicity trade-off, not a bug.

### `missing_tests` — `analyzers/missing_tests.py`
- Pure AST + naming convention, no external dependency.
- **Rule**: for each public top-level function/class in a module, looks
  for a conventionally named test file: `test_<module>.py` or
  `<module>_test.py` next to the source file, or `tests/test_<module>.py`
  at the repo root. If found, checks whether the symbol's name appears
  anywhere in that test file's text.
- **Threshold**: flagged if no test file exists at all ("No test file
  found"), or a test file exists but never mentions the symbol's name
  ("Test file exists but does not appear to reference").
- **Known limitation**: text-only — it can't see indirect coverage
  (e.g. tested only through another function that calls it), so this
  analyzer deliberately over-flags. Precision is expected to be low here;
  the impact/effort scorer is meant to demote false positives using
  broader context (fan-in, churn).

### `duplication` — `analyzers/duplication.py`
- Shells out to `jscpd` (`npm i -g jscpd`), polyglot (Python + JS/TS).
- **Rule**: token-based copy-paste detection, `--min-lines 5 --min-tokens 50`.
- If `jscpd` isn't on `PATH`, this analyzer returns zero findings rather
  than failing — recall for this type is 0 until it's installed. That's
  why `duplication` shows `0` in every run so far in this project.

### `long_parameter_list` — `analyzers/long_parameter_list.py`
- Pure AST, no external dependency.
- **Rule**: for every `def`/`async def`, declared parameter count =
  `len(posonlyargs) + len(args) + len(kwonlyargs)`. The implicit first
  parameter is excluded from the count when it's named `self` or `cls`,
  so instance/class methods aren't penalised for it. `*args`/`**kwargs`
  are never counted.
- **Threshold**: flagged if the counted parameters `> 5` (i.e. 6+).

### `missing_docstring` — `analyzers/missing_docstring.py`
- Pure AST, no external dependency.
- **Rule**: `ast.get_docstring(node) is None or .strip()` is empty (a
  whitespace-only docstring counts as missing). Checked on the module
  itself, and on every `ClassDef`/`FunctionDef`/`AsyncFunctionDef`
  (including nested ones, e.g. methods and closures) whose name doesn't
  start with `_` — which also skips every dunder (`__init__`, `__str__`, …)
  automatically.
- **Threshold**: flagged if a public in-scope symbol has no non-empty
  docstring.
- **Known limitation**: presence-only, deliberately — it never judges
  docstring *quality*, only whether one exists.

### `unused_import` / `unused_variable` — `analyzers/unused_code.py`
- Shells out to `ruff check --select F401,F841 --output-format json`.
  Deliberately doesn't hand-roll AST scope analysis — local-variable
  liveness with closures, comprehensions, augmented assignment, and
  `__all__` re-exports is exactly the edge-case swamp `ruff` already
  handles correctly (same "don't reinvent grep" reasoning as `dead_code`'s
  plain-text approach).
- **Rule**: `F401` (import never used anywhere in its file) →
  `unused_import`; `F841` (local variable assigned but never read) →
  `unused_variable`. The `symbol` field is parsed out of ruff's own
  message text (the backtick-quoted identifier), since ruff's JSON
  doesn't expose it as a separate structured field.
- If `ruff` isn't on `PATH`, this analyzer returns zero findings rather
  than failing — recall for both types is 0 until it's installed, same
  degrade-gracefully pattern as `duplication`/`jscpd`.
- **No double-reporting**: `dead_code` covers unused top-level
  functions/classes; this analyzer covers imports and local variables —
  they don't overlap by construction.

### `magic_number` — `analyzers/magic_numbers.py`
- Pure AST, no external dependency.
- **Rule**: walks numeric literals (`int`/`float` `Constant` nodes; string
  literals are never flagged — that would catch every log message and
  dict key). Two AST gotchas handled explicitly: `bool` is a subclass of
  `int` in Python, so booleans are excluded; and a negative literal like
  `-1` parses as `UnaryOp(USub, Constant(1))`, not `Constant(-1)`, so the
  signed value is normalised before the allowlist check.
- **Allowlist** (never flagged): `{-1, 0, 1, 2}`.
- **Skipped contexts**: the literal is the direct right-hand side of an
  assignment to a `Name` target (e.g. `TIMEOUT = 30` — that assignment
  *is* the fix, not the smell); a default value in a function signature
  (`def f(x=30)`); or the file is a test file (`test_*.py`, `*_test.py`,
  or under a `tests/` directory).
- **Threshold**: flagged if a numeric literal survives every skip above.
- **Known limitation**: heuristic — precision depends entirely on the
  allowlist/skip rules. Measured eval precision for this type is lower
  than the other new analyzers (`0.33`, see `eval/ground_truth.json`) for
  an instructive reason: `eval/sample_repo/src/orders.py` and
  `pricing.py` predate this analyzer and are full of genuine (if
  unplanted) inline literals (`0.95`, `500`, `25`, …) — same documented
  pattern as `dead_code`'s `format_price` false positive. This wasn't
  retrofitted away; it's left as an honest demonstration of what
  "retrofitting a new lint rule onto an existing codebase" actually looks
  like. The impact/effort scorer is expected to demote low-value hits.

### Churn (not a finding type, a scoring signal) — `analyzers/churn.py`
- `git log --name-only` commit counts per file, via subprocess. Returns
  `{}` if there's no `.git` directory or `git` isn't on `PATH`. Feeds
  `agent/scoring.py`'s impact estimate (frequently-changed + already-flagged
  code is classic high-impact debt) — it doesn't produce findings itself.

## Score: how impact/effort is decided

### LLM mode (default, if `GROQ_API_KEY`/`LLM_API_KEY` is set)
`agent/scoring.py` batches up to 10 findings per call, sends each finding's
type/description/metric plus its fan-in, git-commit count, and a retrieved
coding-standard snippet, and asks the model for `impact` (1-5), `effort`
(1-5), and a one-sentence justification per finding, as strict JSON.

**Reproducibility caveat**: each batch is scored independently, and the
model conditions on all ≤10 findings in that same JSON payload -- so batch
*composition* is a hidden variable. Which findings land in the same batch
as a given finding depends on scan order and the total finding count, both
of which can shift between runs (a new finding anywhere earlier in the
list reshuffles every batch boundary after it). That means a finding's
LLM-mode score can change from one run to the next even at temperature 0,
without anything about that finding itself changing. This does **not**
affect detection reproducibility: `main.py eval` grades `scan` output only
(Phase 1, 100% deterministic, see above), never LLM-mode scores. The
**offline heuristic mode below is the reproducible baseline** for
scoring -- same inputs always produce the same impact/effort/justification,
by construction.

### Offline heuristic mode (no key set, or a call fails)
Fully deterministic, in `agent/scoring.py`'s `_heuristic_score()`. As of
this scorer, `justification` is a formatted trace of exactly which rules
below fired -- not just the two raw numbers -- so this path renders the
same as the LLM path in `agent/roadmap.py` (e.g. `"impact 3 (fan-in 4 ≥ 2;
5 commits ≥ 3); effort 1 (mechanical type)"`):

- **Impact** starts at `2`, then:
  - `+1` if fan-in (other files referencing this file) `>= 2`
  - `+1` if commit count `>= 3`
  - `+1` if type is `high_complexity` and `complexity > 20`
  - `-1` if type is `missing_tests` and fan-in `== 0` (demotes the analyzer's
    known over-flagging)
  - clamped to `[1, 5]`
- **Effort** starts at `2`, then:
  - `+1` if type is `high_complexity`
  - `+1` if type is `duplication`
  - `+1` if the finding's line count `> 100`
  - forced to `1` if type is `missing_docstring`, `unused_import`,
    `unused_variable`, or `magic_number` — these fixes are near-mechanical
    (delete the line, or generate/extract one), overriding the bumps above
  - clamped to `[1, 5]`
- Ranked by `impact / effort` ratio for the roadmap tiers (Do now / Plan /
  Backlog, at ratio thresholds 2.0 and 1.0 — see `agent/roadmap.py`).

## Run: how fixes are proposed (always LLM, no offline mode)
`agent/orchestrator.py` gives the model 6 tools (read the finding, read a
code snippet, get coding standards, search the codebase, propose a diff,
run tests in a sandbox) and lets it work through them in a loop, up to 8
turns, until it self-reports resolved/unresolved. `agent/fixgen.py`
generates the actual diff text; nothing here is rule-based — it's entirely
the model's judgment, verified afterward by actually running the test
suite against the proposed patch in a throwaway copy of the repo.

### Tool-execution transport: `--transport {in-process,mcp}`
The model side is identical either way (same 6 tools, same turn budget) --
only how a chosen tool call is *executed* changes:

- **`in-process`** (default): `agent/orchestrator.py::_execute_tool()` calls
  `mcp_server/tools.py`'s functions directly. No subprocess, no protocol.
- **`mcp`**: spawns `python -m mcp_server.server --repo-root <repo>` and
  calls the same 6 tools over a real MCP stdio session (official `mcp` SDK
  client). Verified live: server-side log lines per call, real per-tool
  latency (`agent/orchestrator.py::_print_latency_summary`), and identical
  resolution behavior to the in-process path on the same finding. Session
  setup (spawn + initialize + a tool-schema sanity check) is wrapped in a
  try/except; if that fails, the whole run falls back to in-process and
  prints which transport actually served it -- e.g.
  `[transport] MCP stdio session active (6 tools)` or
  `[transport] MCP unavailable (...), falling back to in-process dispatch`.

Two bugs surfaced and were fixed while wiring this up, both worth knowing
if you extend either transport further:
- `agent/fixgen.py::apply_and_verify()`'s nested subprocess calls (`git
  apply`, `pytest`) didn't redirect `stdin`. Under the `mcp` transport,
  that subprocess inherits the MCP server's own stdin -- the same pipe
  carrying the JSON-RPC protocol -- and could deadlock waiting on it.
  Fixed with `stdin=subprocess.DEVNULL` on both calls.
- `StdioServerParameters` (used to spawn the `mcp`-transport server)
  defaults to a minimal environment (PATH, TEMP, etc.), not the parent
  process's -- so the spawned server had no `GROQ_API_KEY` and every
  server-side `propose_fix` call failed. Fixed by passing
  `env=dict(os.environ)` explicitly.

**Not yet true for either transport**: fix *resolution* quality (a clean
"✅ tests pass" outcome) is bounded by the underlying model's diff-writing
reliability, not by which transport delivered the tool call -- confirmed
by reproducing the identical failure mode on both transports against the
same finding. Groq's `llama-3.1-8b-instant` (the default model) has a
tendency to echo `read_file_snippet`'s `NNN| ` line-number formatting
into its diff output instead of proper unified-diff syntax, which
`git apply` then rejects. See `agent/fixgen.py::_extract_diff()` for the
existing mitigation (salvages valid diff fragments out of prose) --
it doesn't fully solve this specific failure mode.
