"""
rag/index.py

Builds a Chroma collection of (a) code chunks from the target repo and
(b) a small coding-standards corpus, embedded with Voyage's
voyage-code-3 model. The LLM used for reasoning (see agent/llm_client.py)
has no embeddings API of its own, so this is a deliberate two-provider
split: Voyage embeds, the LLM reasons (see agent/scoring.py).

Imports are lazy and everything here is optional: if `voyageai` or
`chromadb` aren't installed, or VOYAGE_API_KEY isn't set, `is_available()`
returns False and callers (rag/retrieval.py) fall back to
rag/standards.py's static lookup table.
"""
from __future__ import annotations

import os
import ast
from typing import List, Dict, Optional

EMBED_MODEL = "voyage-code-3"
COLLECTION_NAME = "code_debt_collector"


def is_available() -> bool:
    if not os.environ.get("VOYAGE_API_KEY"):
        return False
    try:
        import voyageai  # noqa: F401
        import chromadb  # noqa: F401
    except ImportError:
        return False
    return True


def _chunk_python(repo_root: str, rel_path: str, source: str) -> List[Dict]:
    """Chunk by top-level function/class -- keeps embeddings semantically
    coherent instead of arbitrary line windows."""
    chunks = []
    try:
        tree = ast.parse(source, filename=rel_path)
    except SyntaxError:
        return chunks
    lines = source.splitlines()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            end = getattr(node, "end_lineno", node.lineno)
            text = "\n".join(lines[node.lineno - 1:end])
            chunks.append({
                "id": f"{rel_path}:{node.name}:{node.lineno}",
                "text": text,
                "metadata": {"file": rel_path, "symbol": node.name, "line": node.lineno},
            })
    return chunks


def build_index(repo_root: str, py_files: List[str], standards_text: Optional[List[str]] = None):
    """Returns a chroma Collection, populated. Raises if rag isn't available
    -- callers should check is_available() first."""
    import voyageai
    import chromadb

    vo = voyageai.Client(api_key=os.environ["VOYAGE_API_KEY"])
    client = chromadb.Client()
    collection = client.get_or_create_collection(COLLECTION_NAME)

    all_chunks = []
    for rel in py_files:
        with open(os.path.join(repo_root, rel), encoding="utf-8") as f:
            source = f.read()
        all_chunks.extend(_chunk_python(repo_root, rel, source))

    if standards_text:
        for i, text in enumerate(standards_text):
            all_chunks.append({
                "id": f"standard:{i}",
                "text": text,
                "metadata": {"kind": "standard"},
            })

    if not all_chunks:
        return collection

    embeddings = vo.embed(
        [c["text"] for c in all_chunks], model=EMBED_MODEL, input_type="document"
    ).embeddings

    collection.upsert(
        ids=[c["id"] for c in all_chunks],
        embeddings=embeddings,
        documents=[c["text"] for c in all_chunks],
        metadatas=[c["metadata"] for c in all_chunks],
    )
    return collection


def query(collection, text: str, k: int = 5) -> List[Dict]:
    import voyageai
    vo = voyageai.Client(api_key=os.environ["VOYAGE_API_KEY"])
    q_embedding = vo.embed([text], model=EMBED_MODEL, input_type="query").embeddings[0]
    result = collection.query(query_embeddings=[q_embedding], n_results=k)
    hits = []
    for doc, meta, dist in zip(result["documents"][0], result["metadatas"][0], result["distances"][0]):
        hits.append({"text": doc, "metadata": meta, "distance": dist})
    return hits
