from __future__ import annotations

from typing import Any, List

from tools.validators import PlanStepValidator


def validate_plan_steps(plan: List[Any]) -> list[dict]:
    out: list[dict] = []
    for step in plan:
        if isinstance(step, dict):
            out.append(PlanStepValidator(**step).model_dump())
        else:
            out.append(PlanStepValidator(**step.model_dump()).model_dump())
    return out
