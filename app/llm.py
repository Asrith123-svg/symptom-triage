import json
from typing import Protocol

FOLLOWUP_TOPICS = ["onset", "duration", "severity", "medications", "medical_history"]


class LLMClient(Protocol):
    def complete(self, prompt: str) -> str: ...


def build_followup_prompt(missing: list[str]) -> str:
    return (
        "You are helping a symptom intake form. Ask ONE short question that fills a gap. "
        f"Allowed topics: {', '.join(FOLLOWUP_TOPICS)}. "
        f"Missing information: {', '.join(missing)}. "
        'Respond only with JSON: {"question": "...", "topic": "..."}'
    )


def parse_followup(raw: str) -> dict | None:
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict):
        return None
    if data.get("topic") not in FOLLOWUP_TOPICS:
        return None
    question = data.get("question")
    if not isinstance(question, str) or not question.strip():
        return None
    return data


class FakeLLM:
    """Stands in for a real model during tests. Returns a fixed response."""

    def __init__(self, response: str):
        self.response = response

    def complete(self, prompt: str) -> str:
        return self.response