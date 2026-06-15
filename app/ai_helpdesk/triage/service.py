from typing import Any, Protocol

import httpx

from ai_helpdesk.core.ollama import OllamaGenerateResponse, build_triage_prompt
from ai_helpdesk.triage.mapper import normalize_llm_category
from ai_helpdesk.triage.taxonomy import TriageResult, classify_with_rules


class SupportsGenerate(Protocol):
    """Protocol for clients that can generate text from a prompt."""

    async def generate(
        self,
        prompt: str,
        *,
        model: str | None = None,
        stream: bool = False,
        options: dict[str, Any] | None = None,
    ) -> OllamaGenerateResponse:
        """Generate a model response."""


class TriageService:
    """Main orchestration service for help desk message triage."""

    def __init__(self, llm_client: SupportsGenerate) -> None:
        self._llm_client = llm_client

    async def triage_message(self, message: str) -> TriageResult:
        """Classify a message using local rules plus an Ollama-backed LLM."""

        rule_result = classify_with_rules(message)

        if not message.strip():
            return rule_result

        prompt = build_triage_prompt(message)

        try:
            llm_response = await self._llm_client.generate(
                prompt,
                stream=False,
                options={"temperature": 0},
            )
        except httpx.HTTPError:
            return TriageResult(
                category=rule_result.category,
                priority=rule_result.priority,
                confidence=rule_result.confidence,
                reason=f"LLM unavailable; used rule fallback. {rule_result.reason}",
            )

        llm_category = normalize_llm_category(llm_response.response)

        confidence = 0.9 if llm_category == rule_result.category else 0.7

        return TriageResult(
            category=llm_category,
            priority=rule_result.priority,
            confidence=confidence,
            reason=(
                "LLM category normalized successfully. "
                f"Rule fallback suggested {rule_result.category.value}."
            ),
        )
