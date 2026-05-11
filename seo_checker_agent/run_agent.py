from __future__ import annotations

import argparse
import json
import os
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv

load_dotenv(ROOT / ".env")

from agent import run_react_agent
from memory.ingest import ensure_collection_ingested
from planner.executor_agent import execute_plan
from planner.planner_agent import run_planner, write_plan_to_csv

# Global progress tracking
audit_progress = {}
progress_lock = threading.Lock()


def _build_plan_summary(plan: list[dict], planner_used_llm: bool) -> dict:
    planner_meta = plan[0] if plan else {}
    return {
        "planner_used_llm": planner_used_llm,
        "planner_status": planner_meta.get("planner_status", "fallback"),
        "planner_error": planner_meta.get("planner_error"),
        "planner_model": planner_meta.get("planner_model"),
        "steps": [
            {
                "step": step["step"],
                "action": step["action"],
                "tool": step["tool"],
                "uses_llm": bool(step.get("uses_llm", False)),
            }
            for step in plan
        ],
    }


def run_full_pipeline(user_source: str, audit_id: str = None) -> dict:
    if audit_id:
        _update_progress(audit_id, "planning", "Planning audit strategy...")

    ensure_collection_ingested()

    if audit_id:
        _update_progress(audit_id, "planning", "Creating task sequence...")

    plan = run_planner(f"Create an SEO audit plan for this source: {user_source}")
    write_plan_to_csv(plan)
    planner_used_llm = bool(plan and plan[0].get("planner_used_llm"))
    if audit_id:
        _store_plan(audit_id, _build_plan_summary(plan, planner_used_llm))
        planner_message = "Plan created with LLM." if planner_used_llm else "Plan created without LLM."
        _update_progress(audit_id, "planning", planner_message)

    if audit_id:
        _update_progress(audit_id, "fetching", "Fetching content...")

    out = execute_plan(user_source)

    if audit_id:
        _update_progress(audit_id, "parsing", "Parsing HTML structure...")
        time.sleep(0.5)  # Simulate parsing time
        _update_progress(audit_id, "analyzing", "Running SEO analysis...")
        time.sleep(1.0)  # Simulate analysis time
        _update_progress(audit_id, "reporting", "Generating report...")

    if out.get("success"):
        out["stop_reason"] = "end_turn"
        if audit_id:
            _update_progress(audit_id, "completed", "Audit completed successfully!")
    else:
        out["stop_reason"] = "error"
        if audit_id:
            _update_progress(audit_id, "error", f"Audit failed: {out.get('error', 'Unknown error')}")

    return out


def run_react_pipeline(user_source: str, audit_id: str = None) -> dict:
    if audit_id:
        _update_progress(audit_id, "planning", "Planning with AI...")

    ensure_collection_ingested()
    plan = run_planner(f"Create an SEO audit plan for this source: {user_source}")
    write_plan_to_csv(plan)
    planner_used_llm = bool(plan and plan[0].get("planner_used_llm"))
    if audit_id:
        _store_plan(audit_id, _build_plan_summary(plan, planner_used_llm))
        planner_message = "Plan created with LLM." if planner_used_llm else "Plan created without LLM."
        _update_progress(audit_id, "planning", planner_message)

    if audit_id:
        _update_progress(audit_id, "fetching", "Fetching content...")

    return run_react_agent(user_source)


def _update_progress(audit_id: str, step: str, message: str):
    with progress_lock:
        if audit_id not in audit_progress:
            audit_progress[audit_id] = {
                "current_step": "idle",
                "message": "Ready",
                "completed_steps": [],
                "start_time": time.time(),
                "plan": None,
            }

        audit_progress[audit_id]["current_step"] = step
        audit_progress[audit_id]["message"] = message

        if step not in audit_progress[audit_id]["completed_steps"]:
            audit_progress[audit_id]["completed_steps"].append(step)


def _get_progress(audit_id: str) -> dict:
    with progress_lock:
        return audit_progress.get(audit_id, {
            "current_step": "idle",
            "message": "Ready",
            "completed_steps": [],
            "start_time": time.time(),
            "plan": None,
        })


def _store_plan(audit_id: str, plan_summary: dict) -> None:
    with progress_lock:
        if audit_id not in audit_progress:
            audit_progress[audit_id] = {
                "current_step": "idle",
                "message": "Ready",
                "completed_steps": [],
                "start_time": time.time(),
                "plan": None,
            }
        audit_progress[audit_id]["plan"] = plan_summary


def _cleanup_progress(audit_id: str):
    with progress_lock:
        if audit_id in audit_progress:
            del audit_progress[audit_id]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:
        return

    def _send(self, code: int, body: bytes, content_type: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self) -> None:
        self._send(204, b"", "text/plain")

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path or "/"

        if path == "/" or path == "/index.html":
            p = ROOT / "frontend" / "index.html"
            if p.exists():
                return self._send(200, p.read_bytes(), "text/html; charset=utf-8")
            return self._send(404, b"missing index.html", "text/plain")

        if path == "/app.js":
            p = ROOT / "frontend" / "app.js"
            if p.exists():
                return self._send(200, p.read_bytes(), "application/javascript; charset=utf-8")
            return self._send(404, b"missing app.js", "text/plain")

        if path == "/download.js":
            p = ROOT / "frontend" / "download.js"
            if p.exists():
                return self._send(200, p.read_bytes(), "application/javascript; charset=utf-8")
            return self._send(404, b"missing download.js", "text/plain")

        if path.startswith("/progress/"):
            audit_id = path.split("/progress/")[-1]
            progress_data = _get_progress(audit_id)
            return self._send(200, json.dumps(progress_data).encode(), "application/json")

        if path == "/reports/seo_report.pdf":
            pdf = ROOT / "reports" / "seo_report.pdf"
            if pdf.exists():
                return self._send(200, pdf.read_bytes(), "application/pdf")
            return self._send(404, b"report not generated yet", "text/plain")

        return self._send(404, b"not found", "text/plain")

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path not in {"/audit", "/react"}:
            return self._send(404, b"not found", "text/plain")

        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b"{}"
        try:
            data = json.loads(raw.decode("utf-8") or "{}")
        except json.JSONDecodeError:
            return self._send(400, b"invalid json", "text/plain")

        source = (data.get("source") or data.get("url") or data.get("repo") or "").strip()
        html_inline = data.get("html")
        audit_id = data.get("audit_id") or f"audit_{int(time.time())}"

        if isinstance(html_inline, str) and html_inline.strip() and not source:
            upload = ROOT / "reports" / "_uploaded.html"
            upload.write_text(html_inline, encoding="utf-8")
            source = str(upload)
        if not source:
            return self._send(400, json.dumps({"success": False, "error": "missing_source"}).encode(), "application/json")

        try:
            # Initialize progress tracking
            _update_progress(audit_id, "starting", "Initializing audit...")

            # Start audit in background thread for progress tracking
            def run_audit():
                try:
                    if parsed.path == "/audit":
                        out = run_full_pipeline(source, audit_id)
                    else:
                        out = run_react_pipeline(source, audit_id)
                    # Store final result
                    with progress_lock:
                        audit_progress[audit_id]["result"] = out
                except Exception as e:
                    with progress_lock:
                        audit_progress[audit_id]["result"] = {"success": False, "error": str(e)}
                        audit_progress[audit_id]["current_step"] = "error"
                        audit_progress[audit_id]["message"] = f"Error: {str(e)}"

            thread = threading.Thread(target=run_audit, daemon=True)
            thread.start()

            # Return audit ID immediately
            response_data = {
                "success": True,
                "audit_id": audit_id,
                "message": "Audit started. Check progress with /progress/" + audit_id
            }
            body = json.dumps(response_data).encode("utf-8")
            return self._send(200, body, "application/json; charset=utf-8")

        except Exception as e:
            error_response = {"success": False, "error": str(e)}
            body = json.dumps(error_response).encode("utf-8")
            return self._send(500, body, "application/json; charset=utf-8")
def main() -> None:
    parser = argparse.ArgumentParser(description="SEO checker agent")
    parser.add_argument("--serve", action="store_true", help="Start HTTP server")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("command", nargs="?", default="audit", choices=["audit", "react"])
    parser.add_argument("--source", type=str, default="", help="URL, repo URL, or local path")
    args = parser.parse_args()

    if args.serve:
        server = HTTPServer(("0.0.0.0", args.port), Handler)
        print(f"SEO agent listening on http://127.0.0.1:{args.port}")
        server.serve_forever()
        return

    if not args.source:
        print("Usage: python run_agent.py --source <path_or_url>")
        print("   or: python run_agent.py --serve --port 8765")
        sys.exit(1)

    if args.command == "react":
        out = run_react_pipeline(args.source)
    else:
        out = run_full_pipeline(args.source)
    print(json.dumps(out, indent=2, default=str))


if __name__ == "__main__":
    main()
