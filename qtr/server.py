"""A dependency-free HTTP server for the interactive QTR interface.

Serves the web front-end and a small JSON API on the Python standard library
only (no numpy, no web framework). Run::

    python -m qtr.server            # then open http://localhost:8000

Endpoints
---------
GET  /                         the web interface
GET  /api/config               defaults, UI metadata, QTR ladders & reference
GET  /api/model                the single-universe lore (markdown)
POST /api/simulate             run one history -> full snapshot (synchronous)
POST /api/montecarlo           start an ensemble job -> {job_id}
GET  /api/montecarlo/<job_id>  poll job progress / collect the result
"""

from __future__ import annotations

import json
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Dict
from urllib.parse import urlparse

from . import webserialize

_HERE = Path(__file__).resolve().parent
_WEB_CANDIDATES = [_HERE.parent / "web", _HERE / "web"]
WEB_DIR = next((p for p in _WEB_CANDIDATES if p.is_dir()), _WEB_CANDIDATES[0])
_DOCS = _HERE.parent / "docs" / "LORE.md"

_CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8", ".js": "application/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8", ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml", ".ico": "image/x-icon",
}

_JOBS: Dict[str, dict] = {}
_JOBS_LOCK = threading.Lock()
MAX_RUNS, MAX_NODES, MAX_CIVS = 60, 400, 20


def _clamp_scenario(raw: dict):
    n_nodes = int(max(20, min(MAX_NODES, raw.get("n_nodes", 120))))
    n_civs = int(max(1, min(MAX_CIVS, raw.get("n_civs", 6))))
    flat = {k: v for k, v in (raw or {}).items() if k not in ("n_nodes", "n_civs", "n_runs", "record_every")}
    if "sim.t_max" in flat:
        flat["sim.t_max"] = float(max(500.0, min(4000.0, flat["sim.t_max"])))
    return flat, n_nodes, n_civs


def _start_mc_job(raw: dict) -> str:
    flat, n_nodes, n_civs = _clamp_scenario(raw)
    n_runs = int(max(2, min(MAX_RUNS, raw.get("n_runs", 20))))
    job_id = uuid.uuid4().hex[:12]
    with _JOBS_LOCK:
        _JOBS[job_id] = {"status": "running", "done": 0, "total": n_runs, "result": None, "error": None}

    def worker():
        def prog(done, total):
            with _JOBS_LOCK:
                if job_id in _JOBS:
                    _JOBS[job_id]["done"] = done
                    _JOBS[job_id]["total"] = total
        try:
            res = webserialize.ensemble_summary(flat, n_runs, n_nodes, n_civs, progress=prog)
            with _JOBS_LOCK:
                _JOBS[job_id]["result"] = res
                _JOBS[job_id]["status"] = "done"
        except Exception as exc:  # pragma: no cover
            with _JOBS_LOCK:
                _JOBS[job_id]["status"] = "error"
                _JOBS[job_id]["error"] = repr(exc)

    threading.Thread(target=worker, daemon=True).start()
    return job_id


class Handler(BaseHTTPRequestHandler):
    server_version = "QTR/1.0"

    def _json(self, obj, status=200):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _bytes(self, body: bytes, ctype: str, status=200):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_body(self) -> dict:
        length = int(self.headers.get("Content-Length", 0) or 0)
        if length <= 0:
            return {}
        try:
            return json.loads(self.rfile.read(length).decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return {}

    def log_message(self, fmt, *args):
        pass

    def do_GET(self):
        path = urlparse(self.path).path
        if path in ("/", ""):
            return self._serve_static("index.html")
        if path == "/api/config":
            return self._json(webserialize.config_payload())
        if path == "/api/model":
            try:
                text = _DOCS.read_text(encoding="utf-8")
            except OSError:
                text = "# Lore document not found."
            return self._json({"markdown": text})
        if path.startswith("/api/montecarlo/"):
            return self._serve_job(path.rsplit("/", 1)[-1])
        if path.startswith("/api/"):
            return self._json({"error": "unknown endpoint"}, status=404)
        return self._serve_static(path.lstrip("/"))

    def do_POST(self):
        path = urlparse(self.path).path
        if path == "/api/simulate":
            raw = self._read_body()
            flat, n_nodes, n_civs = _clamp_scenario(raw)
            try:
                snap = webserialize.run_snapshot(flat, n_nodes, n_civs)
            except Exception as exc:  # pragma: no cover
                return self._json({"error": repr(exc)}, status=500)
            return self._json(snap)
        if path == "/api/montecarlo":
            return self._json({"job_id": _start_mc_job(self._read_body())})
        return self._json({"error": "unknown endpoint"}, status=404)

    def _serve_job(self, job_id: str):
        with _JOBS_LOCK:
            job = _JOBS.get(job_id)
            if job is None:
                return self._json({"error": "unknown job"}, status=404)
            payload = {"status": job["status"], "done": job["done"], "total": job["total"]}
            if job["status"] == "done":
                payload["result"] = job["result"]
            elif job["status"] == "error":
                payload["error"] = job["error"]
        if payload["status"] in ("done", "error"):
            with _JOBS_LOCK:
                _JOBS.pop(job_id, None)
        return self._json(payload)

    def _serve_static(self, rel: str):
        if not rel:
            rel = "index.html"
        target = (WEB_DIR / rel).resolve()
        try:
            target.relative_to(WEB_DIR.resolve())
        except ValueError:
            return self._json({"error": "forbidden"}, status=403)
        if not target.is_file():
            return self._json({"error": "not found", "path": rel}, status=404)
        ctype = _CONTENT_TYPES.get(target.suffix, "application/octet-stream")
        self._bytes(target.read_bytes(), ctype)


def serve(host: str = "0.0.0.0", port: int = 8000) -> None:
    httpd = ThreadingHTTPServer((host, port), Handler)
    shown = "localhost" if host in ("0.0.0.0", "") else host
    print(f"QTR interactive server running at http://{shown}:{port}")
    print(f"Serving web interface from {WEB_DIR}")
    print("Press Ctrl+C to stop.")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")
        httpd.shutdown()


def main(argv=None) -> None:
    import argparse
    ap = argparse.ArgumentParser(description="QTR interactive web server")
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=8000)
    args = ap.parse_args(argv)
    serve(args.host, args.port)


if __name__ == "__main__":
    main()
