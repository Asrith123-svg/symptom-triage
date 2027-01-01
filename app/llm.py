import json
import os
from typing import Protocol

import httpx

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


class AnthropicClient:
    def __init__(self, api_key: str | None = None, model: str | None = None):
        self.api_key = api_key or os.getenv("LLM_API_KEY")
        self.model = model or os.getenv("LLM_MODEL", "claude-haiku-5-5")
        if not self.api_key:
            raise RuntimeError("LLM_API_KEY is not set")

    def complete(self, prompt: str) -> str:
        response = httpx.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": self.model,
                "max_tokens": 200,
                "messages": [{"role": "user", "content": prompt}],
            },
            timeout=20,
        )
        response.raise_for_status()
        return "".join(
            block.get("text", "")
            for block in response.json()["content"]
            if block.get("type") == "text"
        )


class GeminiClient:
    def __init__(self, api_key: str | None = None, model: str | None = None):
        self.api_key = api_key or os.getenv("LLM_API_KEY")
        self.model = model or os.getenv("LLM_MODEL", "gemini-flash-latest")
        if not self.api_key:
            raise RuntimeError("LLM_API_KEY is not set")

    def complete(self, prompt: str) -> str:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        response = httpx.post(
            url,
            headers={"x-goog-api-key": self.api_key, "content-type": "application/json"},
            json={
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"maxOutputTokens": 1024},
            },
            timeout=20,
        )
        response.raise_for_status()
        candidates = response.json().get("candidates", [])
        if not candidates:
            return ""
        return "".join(p.get("text", "") for p in candidates[0]["content"]["parts"])