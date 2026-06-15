import httpx
import pytest

from ai_helpdesk.core.ollama import OllamaGenerateResponse
from ai_helpdesk.triage.service import TriageService
from ai_helpdesk.triage.taxonomy import TriageCategory, TriagePriority


class FakeLLMClient:
    def __init__(self, response: str, should_fail: bool = False) -> None:
        self.response = response
        self.should_fail = should_fail
        self.prompts: list[str] = []

    async def generate(self, prompt: str, **_: object) -> OllamaGenerateResponse:
        self.prompts.append(prompt)

        if self.should_fail:
            raise httpx.ConnectError("Ollama unavailable")

        return OllamaGenerateResponse(model="fake-model", response=self.response)


@pytest.mark.anyio
async def test_triage_service_uses_llm_category() -> None:
    client = FakeLLMClient("account_access")
    service = TriageService(client)

    result = await service.triage_message("I cannot log in after resetting my password.")

    assert result.category == TriageCategory.ACCOUNT_ACCESS
    assert result.priority == TriagePriority.NORMAL
    assert result.confidence == 0.9
    assert client.prompts


@pytest.mark.anyio
async def test_triage_service_preserves_urgent_rule_priority() -> None:
    client = FakeLLMClient("bug_report")
    service = TriageService(client)

    result = await service.triage_message("Production is down because the app returns 500.")

    assert result.category == TriageCategory.BUG_REPORT
    assert result.priority == TriagePriority.URGENT


@pytest.mark.anyio
async def test_triage_service_falls_back_to_rules_when_llm_fails() -> None:
    client = FakeLLMClient("general", should_fail=True)
    service = TriageService(client)

    result = await service.triage_message("I was charged twice on my invoice.")

    assert result.category == TriageCategory.BILLING
    assert result.reason.startswith("LLM unavailable")


@pytest.mark.anyio
async def test_triage_service_returns_rule_result_for_empty_message() -> None:
    client = FakeLLMClient("billing")
    service = TriageService(client)

    result = await service.triage_message("   ")

    assert result.category == TriageCategory.GENERAL
    assert result.priority == TriagePriority.LOW
    assert client.prompts == []
