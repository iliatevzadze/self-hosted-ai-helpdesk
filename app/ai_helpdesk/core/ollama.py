from typing import Any

import httpx
from pydantic import BaseModel, Field

from ai_helpdesk.core.config import Settings


class OllamaGenerateResponse(BaseModel):
    """Subset of the Ollama generate response used by this service."""

    model: str
    response: str
    done: bool = True
    done_reason: str | None = None
    total_duration: int | None = None


class OllamaClient:
    """Small async client for the local Ollama API."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = httpx.AsyncClient(
            base_url=settings.ollama_base_url,
            timeout=settings.request_timeout_seconds,
        )

    async def close(self) -> None:
        """Close the underlying HTTP client."""
        await self._client.aclose()

    async def generate(
        self,
        prompt: str,
        *,
        model: str | None = None,
        stream: bool = False,
        options: dict[str, Any] | None = None,
    ) -> OllamaGenerateResponse:
        """Generate a response from Ollama."""

        payload: dict[str, Any] = {
            "model": model or self._settings.ollama_model,
            "prompt": prompt,
            "stream": stream,
        }

        if options:
            payload["options"] = options

        response = await self._client.post("/api/generate", json=payload)
        response.raise_for_status()

        return OllamaGenerateResponse.model_validate(response.json())


class TriagePrompt(BaseModel):
    """Prompt input for local help desk classification."""

    message: str = Field(min_length=1)


def build_triage_prompt(message: str) -> str:
    """Build a strict prompt for category-only help desk triage."""

    return (
        "Return only one label.\n"
        "Allowed labels: billing, technical_support, account_access, bug_report, general.\n"
        f"Message: {message.strip()}"
    )
