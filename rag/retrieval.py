"""
rag/retrieval.py

Two things the scorer (agent/scoring.py) leans on:

  get_standards(query)      -> grounds severity judgments in real retrieved
                                guidance when RAG is configured, else falls
                                back to the static lookup table.
  enrich_fan_in(file, repo) -> real fan-in signal (how many other files
                                import this one) -- pure textual grep, no
                                embeddings needed, but grouped here since
                                it's part of the "ground the scorer in real
                                signals" phase.
"""
from __future__ import annotations

import os
import re
from typing import List, Dict, Optional

from rag import index as rag_index
from rag import standards as static_standards

_collection = None
_rag_checked = False


def _get_collection(repo_root: str, py_files: List[str]):
    global _collection, _rag_checked
    if _rag_checked:
        return _collection
    _rag_checked = True
    if not rag_index.is_available():
        _collection = None
        return None
    try:
        _collection = rag_index.build_index(
            repo_root, py_files, standards_text=list(static_standards.STATIC_STANDARDS.values())
        )
    except Exception:
        _collection = None
    return _collection


def get_standards(finding_type: str, repo_root: str = "", py_files: Optional[List[str]] = None) -> str:
    """Ground severity judgments in retrieved coding-standards guidance.
    Falls back to a static table when RAG isn't configured/available."""
    py_files = py_files or []
    if repo_root:
        collection = _get_collection(repo_root, py_files)
        if collection is not None:
            try:
                hits = rag_index.query(collection, finding_type, k=2)
                relevant = [h["text"] for h in hits if h["metadata"].get("kind") == "standard"]
                if relevant:
                    return " ".join(relevant)
            except Exception:
                pass
    return static_standards.lookup(finding_type)


def enrich_fan_in(repo_root: str, rel_path: str, all_py_files: List[str]) -> int:
    """Counts how many other files import/reference this module by name --
    a simple but real signal for "this is load-bearing code", used to
    weight impact scores upward."""
    module_name = os.path.splitext(os.path.basename(rel_path))[0]
    if module_name == "__init__":
        module_name = os.path.basename(os.path.dirname(rel_path))
    pattern = re.compile(rf"\b(import\s+{re.escape(module_name)}\b|from\s+[\w.]*{re.escape(module_name)}\b)")

    fan_in = 0
    for other in all_py_files:
        if other == rel_path:
            continue
        try:
            with open(os.path.join(repo_root, other), encoding="utf-8") as f:
                src = f.read()
        except OSError:
            continue
        if pattern.search(src):
            fan_in += 1
    return fan_in

