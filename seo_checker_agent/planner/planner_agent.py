from __future__ import annotations

import csv
import json
import os
import re
from pathlib import Path

from groq import Groq
from dotenv import load_dotenv

from planner.validator import validate_plan_steps

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "planner" / "task_plan.csv"
EXECUTION_TOOL_LLM_USAGE = {
    "fetch_source": False,
    "parse_html": False,
    "analyze_seo": False,
    "report_writer": False,
}

load_dotenv(ROOT / ".env")

PLANNER_PROMPT = """You are a planning agent for an SEO audit pipeline.

Generate an ordered SEO analysis plan as a JSON array ONLY (no markdown fences, no prose).
Each element must be an object with keys: step (int starting at 1), action (short string), tool (string), params (object).

Allowed tools exactly: fetch_source, parse_html, analyze_seo, report_writer.

Typical flow:
1) fetch_source with params {\"source\": \"<USER_SOURCE_PLACEHOLDER>\"}
2) parse_html with params {\"html\": \"__FROM_STATE__\"}  (executor will inject HTML)
3) analyze_seo with params {\"parsed_data\": \"__FROM_STATE__\"}
4) report_writer with params {\"analysis_result\": \"__FROM_STATE__\"}

Use the placeholder __USER_SOURCE__ inside fetch_source params source value; the system replaces it.
For other steps, keep params as shown with string placeholders __FROM_STATE__ (executor replaces).

Return ONLY valid JSON array."""


def _extract_json_array(text: str) -> list:
    text = text.strip()
    m = re.search(r"\[[\s\S]*\]", text)
    if not m:
        raise ValueError("planner_response_not_json_array")
    return json.loads(m.group(0))


def run_planner(request: str) -> list[dict]:
    api_key = os.environ.get("GROQ_API_KEY")
    model = os.environ.get("GROQ_MODEL", "llama-3.1-8b-instant")
    if not api_key:
        return _annotate_plan(
            _default_plan(),
            planner_used_llm=False,
            planner_status="fallback",
            planner_error="missing_GROQ_API_KEY",
            planner_model=model,
        )
    try:
        client = Groq(api_key=api_key)
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": PLANNER_PROMPT},
                {"role": "user", "content": request}
            ],
            max_tokens=1200,
            temperature=0.1
        )
        text = response.choices[0].message.content
        plan = _extract_json_array(text)
        return _annotate_plan(
            validate_plan_steps(plan),
            planner_used_llm=True,
            planner_status="llm",
            planner_error=None,
            planner_model=model,
        )
    except Exception as exc:
        return _annotate_plan(
            _default_plan(),
            planner_used_llm=False,
            planner_status="fallback",
            planner_error=f"{type(exc).__name__}: {exc}",
            planner_model=model,
        )


def _default_plan() -> list[dict]:
    return validate_plan_steps(
        [
            {
                "step": 1,
                "action": "Fetch source",
                "tool": "fetch_source",
                "params": {"source": "__USER_SOURCE__"},
            },
            {
                "step": 2,
                "action": "Parse HTML",
                "tool": "parse_html",
                "params": {"html": "__FROM_STATE__"},
            },
            {
                "step": 3,
                "action": "Analyze SEO",
                "tool": "analyze_seo",
                "params": {"parsed_data": "__FROM_STATE__"},
            },
            {
                "step": 4,
                "action": "Generate report",
                "tool": "report_writer",
                "params": {"analysis_result": "__FROM_STATE__"},
            },
        ]
    )


def _annotate_plan(
    plan: list[dict],
    planner_used_llm: bool,
    planner_status: str,
    planner_error: str | None,
    planner_model: str,
) -> list[dict]:
    annotated: list[dict] = []
    for step in plan:
        item = dict(step)
        item["uses_llm"] = EXECUTION_TOOL_LLM_USAGE.get(item["tool"], False)
        annotated.append(item)

    if annotated:
        annotated[0]["planner_used_llm"] = planner_used_llm
        annotated[0]["planner_status"] = planner_status
        annotated[0]["planner_error"] = planner_error
        annotated[0]["planner_model"] = planner_model
    return annotated


def write_plan_to_csv(plan: list[dict], path: Path | None = None) -> Path:
    target = path or CSV_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    with open(target, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["step", "action", "tool", "uses_llm", "status"])
        for step in plan:
            writer.writerow(
                [
                    step["step"],
                    step["action"],
                    step["tool"],
                    "Yes" if step.get("uses_llm") else "No",
                    "Pending",
                ]
            )
    return target
