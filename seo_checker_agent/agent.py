from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from groq import Groq
import pandas as pd
from dotenv import load_dotenv

from tools.registry import TOOL_REGISTRY
from tools.tool_schema import get_agent_tools_schema

ROOT = Path(__file__).resolve().parent
CSV_PATH = ROOT / "planner" / "task_plan.csv"

load_dotenv(ROOT / ".env")

MAX_ITERATIONS = 20


def _openai_style_to_anthropic_tools(schemas: list[dict]) -> list[dict]:
    out: list[dict] = []
    for t in schemas:
        fn = t["function"]
        params = fn.get("parameters") or {}
        out.append(
            {
                "name": fn["name"],
                "description": fn.get("description", ""),
                "input_schema": {
                    "type": "object",
                    "properties": params.get("properties", {}),
                    "required": params.get("required", []),
                },
            }
        )
    return out


def _mark_tool_row_done(tool_name: str) -> None:
    if not CSV_PATH.exists():
        return
    df = pd.read_csv(CSV_PATH)
    mask = (df["tool"] == tool_name) & (df["status"] == "Pending")
    if mask.any():
        idx = df.index[mask][0]
        df.loc[idx, "status"] = "Done"
        df.to_csv(CSV_PATH, index=False)


def _invoke_tool(name: str, tool_input: dict[str, Any]) -> dict[str, Any]:
    fn = TOOL_REGISTRY.get(name)
    if not fn:
        return {"success": False, "error": f"unknown_tool:{name}"}
    try:
        if name == "fetch_source":
            res = fn(**tool_input)
        elif name == "parse_html":
            res = fn(**tool_input)
        elif name == "analyze_seo":
            res = fn(**tool_input)
        elif name == "report_writer":
            res = fn(**tool_input)
        else:
            return {"success": False, "error": "unhandled"}
        out = res.model_dump() if hasattr(res, "model_dump") else dict(res)
        if out.get("success"):
            _mark_tool_row_done(name)
        return out
    except Exception as e:
        return {"success": False, "error": str(e)}


def run_react_agent(user_source: str, extra_context: str | None = None) -> dict[str, Any]:
    """
    Note: Groq doesn't support tool calling like Anthropic.
    This function currently falls back to the full pipeline.
    For proper ReAct functionality, consider using Anthropic or OpenAI.
    """
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        return {"success": False, "error": "missing_GROQ_API_KEY", "stop_reason": "error"}

    # For now, fall back to full pipeline since Groq doesn't support tool calling
    from run_agent import run_full_pipeline
    return run_full_pipeline(user_source)
