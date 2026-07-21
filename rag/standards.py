"""
rag/standards.py

Static coding-standards fallback, used when Voyage/Chroma aren't
configured (no VOYAGE_API_KEY, or `chromadb`/`voyageai` not installed).
Keeps a keyword -> guidance mapping so `get_standards()` still returns
something useful in offline / no-network environments.
"""

STATIC_STANDARDS = {
    "high_complexity": (
        "Prefer early returns/guard clauses over nested conditionals. "
        "Extract branches with 3+ nesting levels into named helper functions. "
        "Cyclomatic complexity above 10 should be split by responsibility, "
        "not just by line count."
    ),
    "long_function": (
        "A function should do one thing. Split by extracting cohesive blocks "
        "(setup / core logic / teardown) into named helpers. Prefer "
        "composition over one long procedural script."
    ),
    "duplication": (
        "Duplicated logic should be extracted into a shared function/module. "
        "If the duplication is only superficially similar (different domain "
        "concepts that happen to look alike), leave it -- premature "
        "abstraction is worse than duplication."
    ),
    "missing_tests": (
        "Public functions and classes should have at least one test "
        "exercising their primary contract and one edge case. Prefer "
        "behavior-based test names (test_returns_empty_on_no_input) over "
        "implementation-based ones."
    ),
    "dead_code": (
        "Unreferenced code should be deleted, not commented out -- version "
        "control is the archive. If it's a planned extension point, add a "
        "TODO with a tracking issue instead of leaving inert code."
    ),
}


def lookup(query: str) -> str:
    q = query.lower()
    for key, guidance in STATIC_STANDARDS.items():
        if key.replace("_", " ") in q or key in q:
            return guidance
    return (
        "General guidance: prefer small, well-named, single-responsibility "
        "functions; keep test coverage close to the code it exercises; "
        "delete rather than comment out dead code."
    )
