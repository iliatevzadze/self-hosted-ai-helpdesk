import httpx
import pytest

from ai_helpdesk.core.config import Settings
from ai_helpdesk.core.ollama import OllamaClient, build_triage_prompt


def test_build_triage_prompt_contains_allowed_labels() -> None:
    prompt = build_triage_prompt("I cannot log in.")

    assert "billing" in prompt
    assert "technical_support" in prompt
    assert "account_access" in prompt
    assert "bug_report" in prompt
    assert "general" in prompt
    assert "I cannot log in." in prompt


@pytest.mark.anyio
async def test_ollama_client_generate() -> None:
    async def handler(request: httpx.Request) -> httpx.Response:
        payload = httpx.Response(200, json={"model": "test-model", "response": "account_access"})
        assert request.url.path == "/api/generate"
        return payload

    settings = Settings(
        ollama_base_url="http://testserver",
        ollama_model="test-model",
    )

    client = OllamaClient(settings)
    client._client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        base_url=settings.ollama_base_url,
    )

    try:
        result = await client.generate("Classify this.")
    finally:
        await client.close()

    assert result.model == "test-model"
    assert result.response == "account_access"
