"""FastAPI backend for the Code Debt Collector web UI.

Wraps the existing CLI (main.py scan/score/run/eval) as background jobs with
live log streaming (SSE), and serves the JSON/Markdown artifacts the pipeline
writes into `<repo>/.code_debt/`.

Run:  uvicorn server.app:app --reload --port 8000
"""
from __future__ import annotations

import asyncio
import itertools
import json
import os
import subprocess
import sys
import threading
import time
from typing import Dict, List, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

app = FastAPI(title="Code Debt Collector API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------------------------------
# Job manager
# --------------------------------------------------------------------------

VALID_COMMANDS = {"scan", "score", "run", "eval"}


class JobRequest(BaseModel):
    command: str
    repo: str
    top_n: int = 10
    no_fixes: bool = False
    no_rag: bool = False
    strategy: str = "multi"
    transport: str = "in-process"


class Job:
    _ids = itertools.count(1)

    def __init__(self, req: JobRequest):
        self.id = next(Job._ids)
        self.command = req.command
        self.repo = os.path.abspath(req.repo)
        self.status = "running"
        self.returncode: Optional[int] = None
        self.started_at = time.time()
        self.finished_at: Optional[float] = None
        self.lines: List[str] = []
        self.argv = self._build_argv(req)

    def _build_argv(self, req: JobRequest) -> List[str]:
        debt = os.path.join(self.repo, ".code_debt")
        os.makedirs(debt, exist_ok=True)
        argv = [sys.executable, "main.py", req.command]
        if req.command == "scan":
            argv += ["--repo", self.repo, "-o", os.path.join(debt, "findings.json"), "--quiet"]
        elif req.command == "score":
            argv += ["--repo", self.repo,
                     "-i", os.path.join(debt, "findings.json"),
                     "-o", os.path.join(debt, "scored.json")]
            if req.no_rag:
                argv.append("--no-rag")
        elif req.command == "run":
            argv += ["--repo", self.repo, "-o", os.path.join(debt, "roadmap.md"),
                     "--top-n", str(req.top_n),
                     "--strategy", req.strategy, "--transport", req.transport]
            if req.no_fixes:
                argv.append("--no-fixes")
        elif req.command == "eval":
            argv += ["--repo", self.repo]
        return argv

    def to_dict(self, with_lines: bool = False) -> Dict:
        d = {
            "id": self.id, "command": self.command, "repo": self.repo,
            "status": self.status, "returncode": self.returncode,
            "started_at": self.started_at, "finished_at": self.finished_at,
            "line_count": len(self.lines),
        }
        if with_lines:
            d["lines"] = self.lines
        return d


JOBS: Dict[int, Job] = {}
JOBS_LOCK = threading.Lock()


def _run_job(job: Job) -> None:
    env = dict(os.environ, PYTHONUNBUFFERED="1", PYTHONIOENCODING="utf-8")
    try:
        proc = subprocess.Popen(
            job.argv, cwd=PROJECT_ROOT, env=env,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, encoding="utf-8", errors="replace",
        )
        assert proc.stdout is not None
        for line in proc.stdout:
            job.lines.append(line.rstrip("\n"))
        job.returncode = proc.wait()
        job.status = "succeeded" if job.returncode == 0 else "failed"
    except Exception as e:  # noqa: BLE001 -- job failure must land in the job record
        job.lines.append(f"[server] job crashed: {e}")
        job.status = "failed"
    finally:
        job.finished_at = time.time()


@app.post("/api/jobs")
def create_job(req: JobRequest):
    if req.command not in VALID_COMMANDS:
        raise HTTPException(400, f"unknown command '{req.command}'")
    if not os.path.isdir(req.repo):
        raise HTTPException(400, f"repo path does not exist: {req.repo}")
    with JOBS_LOCK:
        running = [j for j in JOBS.values() if j.status == "running"]
        if running:
            raise HTTPException(409, f"job #{running[0].id} ({running[0].command}) is still running")
        job = Job(req)
        JOBS[job.id] = job
    threading.Thread(target=_run_job, args=(job,), daemon=True).start()
    return job.to_dict()


@app.get("/api/jobs")
def list_jobs():
    return [j.to_dict() for j in sorted(JOBS.values(), key=lambda j: -j.id)]


@app.get("/api/jobs/{job_id}")
def get_job(job_id: int):
    job = JOBS.get(job_id)
    if not job:
        raise HTTPException(404, "no such job")
    return job.to_dict(with_lines=True)


@app.get("/api/jobs/{job_id}/stream")
async def stream_job(job_id: int):
    job = JOBS.get(job_id)
    if not job:
        raise HTTPException(404, "no such job")

    async def gen():
        sent = 0
        while True:
            while sent < len(job.lines):
                yield f"data: {json.dumps({'line': job.lines[sent]})}\n\n"
                sent += 1
            if job.status != "running":
                yield f"event: done\ndata: {json.dumps(job.to_dict())}\n\n"
                return
            await asyncio.sleep(0.25)

    return StreamingResponse(gen(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


# --------------------------------------------------------------------------
# Data endpoints
# --------------------------------------------------------------------------

def _repo_root(repo: str) -> str:
    root = os.path.abspath(repo)
    if not os.path.isdir(root):
        raise HTTPException(400, f"repo path does not exist: {root}")
    return root


def _read_json(repo: str, name: str, fallback_root: bool = True):
    root = _repo_root(repo)
    candidates = [os.path.join(root, ".code_debt", name)]
    if fallback_root:
        candidates.append(os.path.join(root, name))
    for path in candidates:
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as f:
                return json.load(f)
    return None


@app.get("/api/health")
def health():
    return {"ok": True, "project_root": PROJECT_ROOT}


@app.get("/api/repos")
def suggested_repos():
    names = [".", "addition", os.path.join("eval", "sample_repo")]
    out = []
    for n in names:
        path = os.path.abspath(os.path.join(PROJECT_ROOT, n))
        if os.path.isdir(path):
            out.append({"label": os.path.basename(path) or "project root", "path": path})
    return out


@app.get("/api/repo/validate")
def validate_repo(path: str = Query(...)):
    root = os.path.abspath(path)
    ok = os.path.isdir(root)
    py_count = 0
    if ok:
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames
                           if d not in {".git", ".venv", "venv", "node_modules", "__pycache__"}]
            py_count += sum(1 for f in filenames if f.endswith(".py"))
    debt = os.path.join(root, ".code_debt")
    return {
        "ok": ok, "path": root, "py_files": py_count,
        "has_findings": os.path.isfile(os.path.join(debt, "findings.json")),
        "has_scored": os.path.isfile(os.path.join(debt, "scored.json")),
        "has_fixes": os.path.isfile(os.path.join(debt, "fixes.json")),
        "has_roadmap": os.path.isfile(os.path.join(debt, "roadmap.md")),
    }


@app.get("/api/data/findings")
def get_findings(repo: str = Query(...)):
    return _read_json(repo, "findings.json") or []


@app.get("/api/data/scored")
def get_scored(repo: str = Query(...)):
    return _read_json(repo, "scored.json") or []


@app.get("/api/data/fixes")
def get_fixes(repo: str = Query(...)):
    return _read_json(repo, "fixes.json", fallback_root=False) or {}


@app.get("/api/data/roadmap")
def get_roadmap(repo: str = Query(...)):
    root = _repo_root(repo)
    for path in (os.path.join(root, ".code_debt", "roadmap.md"),
                 os.path.join(root, "roadmap.md")):
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as f:
                return {"markdown": f.read(), "path": path}
    return {"markdown": None, "path": None}


@app.get("/api/data/snippet")
def get_snippet(repo: str = Query(...), path: str = Query(...),
                start: int = Query(1, ge=1), end: int = Query(1, ge=1)):
    root = _repo_root(repo)
    full = os.path.realpath(os.path.join(root, path))
    if not full.startswith(os.path.realpath(root) + os.sep):
        raise HTTPException(400, "path escapes repo root")
    if not os.path.isfile(full):
        raise HTTPException(404, f"no such file: {path}")
    with open(full, encoding="utf-8", errors="replace") as f:
        lines = f.read().splitlines()
    # pad a little context around the finding
    lo = max(1, start - 3)
    hi = min(len(lines), end + 3)
    return {
        "path": path, "line_start": lo, "line_end": hi, "total_lines": len(lines),
        "lines": lines[lo - 1:hi],
    }
