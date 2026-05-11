from __future__ import annotations

from typing import Any, List

from pydantic import BaseModel, field_validator

from tools.models import ParseHTMLResult, ParsedSEOData, SEOAnalysisResult


class SEOScoreValidator(BaseModel):
    score: int

    @field_validator("score")
    @classmethod
    def validate_score(cls, value: int) -> int:
        if value < 0 or value > 100:
            raise ValueError("SEO score must be between 0 and 100")
        return value


class PlanStepValidator(BaseModel):
    step: int
    action: str
    tool: str
    params: dict
    uses_llm: bool = False

    @field_validator("step")
    @classmethod
    def step_positive(cls, v: int) -> int:
        if v < 1:
            raise ValueError("step must be >= 1")
        return v

    @field_validator("tool")
    @classmethod
    def known_tool(cls, v: str) -> str:
        allowed = {"fetch_source", "parse_html", "analyze_seo", "report_writer"}
        if v not in allowed:
            raise ValueError(f"tool must be one of {allowed}")
        return v


def validate_llm_plan(plan: list) -> list[dict]:
    validated: list[dict] = []
    for step in plan:
        validated.append(PlanStepValidator(**step).model_dump())
    return validated


def validate_parsed_data(data: ParsedSEOData | dict) -> ParsedSEOData:
    if isinstance(data, ParsedSEOData):
        return data
    return ParsedSEOData.model_validate(data)


def validate_parse_result(result: ParseHTMLResult) -> None:
    if not result.success:
        return
    if result.data is None:
        raise ValueError("ParseHTMLResult missing data on success")
    _ = ParsedSEOData.model_validate(result.data.model_dump())


def validate_analysis_scores(result: SEOAnalysisResult) -> None:
    for name in (
        "overall_score",
        "technical_score",
        "onpage_score",
        "accessibility_score",
        "security_score",
    ):
        SEOScoreValidator(score=int(getattr(result, name)))


def validate_priority_severity(issues: List[Any]) -> None:
    allowed = {"low", "medium", "high", "info"}
    for issue in issues:
        sev = getattr(issue, "severity", None) or issue.get("severity")
        if sev not in allowed:
            raise ValueError(f"Invalid severity: {sev}")
