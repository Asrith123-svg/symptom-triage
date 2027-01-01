from typing import Literal
from pydantic import BaseModel, Field


class SymptomIn(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    duration_days: int = Field(ge=0, le=3650)
    severity: Literal["mild", "moderate", "severe"]


class CaseIn(BaseModel):
    age: int = Field(ge=0, le=120)
    sex: Literal["female", "male", "other"]
    complaint: str = Field(min_length=1, max_length=255)
    symptoms: list[SymptomIn] = []

class ReviewIn(BaseModel):
    reviewer: str = Field(min_length=1, max_length=80)
    new_status: Literal["ready_for_triage", "escalated_urgent", "needs_followup", "closed"]
    reason: str = Field(default="", max_length=255)