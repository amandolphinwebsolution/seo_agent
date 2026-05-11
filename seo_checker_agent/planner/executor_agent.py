from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from tools.analyze_seo import analyze_seo
from tools.fetch_source import fetch_source
from tools.models import FetchSourceResult, ParseHTMLResult, SEOAnalysisResult
from tools.parse_html import parse_html
from tools.registry import TOOL_REGISTRY
from tools.report_writer import report_writer

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CSV = ROOT / "planner" / "task_plan.csv"


def _mark_done(csv_path: Path, step_num: int) -> None:
    df = pd.read_csv(csv_path)
    df.loc[df["step"] == step_num, "status"] = "Done"
    df.to_csv(csv_path, index=False)


def _mark_failed(csv_path: Path, step_num: int, err: str) -> None:
    df = pd.read_csv(csv_path)
    df.loc[df["step"] == step_num, "status"] = f"Failed:{err[:80]}"
    df.to_csv(csv_path, index=False)


def execute_plan(user_source: str, csv_path: Path | None = None) -> dict[str, Any]:
    """
    Execute planner CSV sequentially. Injects pipeline state for placeholder params.
    """
    path = csv_path or DEFAULT_CSV
    df = pd.read_csv(path)
    df = df.sort_values("step")

    state: dict[str, Any] = {
        "html": None,
        "parsed": None,
        "analysis": None,
        "ttfb_ms": None,
        "user_source": user_source,
    }

    for _, row in df.iterrows():
        step_num = int(row["step"])
        tool_name = str(row["tool"])
        if not TOOL_REGISTRY.get(tool_name):
            _mark_failed(path, step_num, f"unknown_tool:{tool_name}")
            return {"success": False, "error": f"unknown_tool:{tool_name}", "step": step_num}

        if tool_name == "fetch_source":
            res: FetchSourceResult = fetch_source(user_source)
            if not res.success:
                _mark_failed(path, step_num, res.error or "fetch_failed")
                return {"success": False, "error": res.error, "step": step_num, "tool": tool_name}
            state["html"] = res.content
            state["ttfb_ms"] = res.ttfb_ms
            _mark_done(path, step_num)

        elif tool_name == "parse_html":
            html = state["html"]
            if not html:
                _mark_failed(path, step_num, "no_html")
                return {"success": False, "error": "no_html", "step": step_num}
            base = user_source if user_source.startswith("http") else None
            pr: ParseHTMLResult = parse_html(html, base_url=base)
            if not pr.success or not pr.data:
                _mark_failed(path, step_num, pr.error or "parse_failed")
                return {"success": False, "error": pr.error, "step": step_num}
            d = pr.data
            if base and not d.base_url:
                d = d.model_copy(update={"base_url": base})
            state["parsed"] = d
            _mark_done(path, step_num)

        elif tool_name == "analyze_seo":
            if not state["parsed"]:
                _mark_failed(path, step_num, "no_parsed")
                return {"success": False, "error": "no_parsed", "step": step_num}
            pdump = state["parsed"].model_dump()
            ar: SEOAnalysisResult = analyze_seo(
                pdump,
                raw_html=state.get("html"),
                ttfb_ms=state.get("ttfb_ms"),
            )
            if not ar.success:
                _mark_failed(path, step_num, ar.error or "analyze_failed")
                return {"success": False, "error": ar.error, "step": step_num}
            state["analysis"] = ar
            _mark_done(path, step_num)

        elif tool_name == "report_writer":
            if not state["analysis"]:
                _mark_failed(path, step_num, "no_analysis")
                return {"success": False, "error": "no_analysis", "step": step_num}
            rr = report_writer(state["analysis"].model_dump())
            if not rr.success:
                _mark_failed(path, step_num, rr.error or "report_failed")
                return {"success": False, "error": rr.error, "step": step_num}
            _mark_done(path, step_num)
        else:
            _mark_failed(path, step_num, "unhandled_tool")
            return {"success": False, "error": "unhandled_tool", "step": step_num}

    return {
        "success": True,
        "analysis": state["analysis"].model_dump() if state["analysis"] else None,
        "report_path": str(ROOT / "reports" / "seo_report.pdf"),
    }
