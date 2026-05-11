from __future__ import annotations

from typing import Any, Dict

from pydantic import BaseModel, Field


class TaskStep(BaseModel):
    step: int
    action: str
    tool: str
    params: Dict[str, Any] = Field(default_factory=dict)
    uses_llm: bool = False
    status: str = "Pending"
