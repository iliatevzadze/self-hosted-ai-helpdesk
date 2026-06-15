from fastapi.testclient import TestClient

from ai_helpdesk.api.main import app, get_triage_service
from ai_helpdesk.triage.taxonomy import TriageCategory, TriagePriority, TriageResult


class FakeTriageService:
    async def triage_message(self, message: str) -> TriageResult:
        return TriageResult(
            category=TriageCategory.ACCOUNT_ACCESS,
            priority=TriagePriority.NORMAL,
            confidence=0.91,
            reason=f"Fake webhook triage for: {message}",
        )


def test_chatwoot_webhook_triages_top_level_content() -> None:
    app.dependency_overrides[get_triage_service] = lambda: FakeTriageService()
    client = TestClient(app)

    try:
        response = client.post(
            "/webhooks/chatwoot",
            json={
                "event": "message_created",
                "content": "I cannot log in after resetting my password.",
                "message_type": "incoming",
            },
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    body = response.json()

    assert body["processed"] is True
    assert body["event"] == "message_created"
    assert body["extracted_message"] == "I cannot log in after resetting my password."
    assert body["triage"]["category"] == "account_access"


def test_chatwoot_webhook_triages_nested_message_content() -> None:
    app.dependency_overrides[get_triage_service] = lambda: FakeTriageService()
    client = TestClient(app)

    try:
        response = client.post(
            "/webhooks/chatwoot",
            json={
                "event": "message_created",
                "message": {
                    "content": "I cannot log in after resetting my password.",
                },
            },
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json()["processed"] is True


def test_chatwoot_webhook_skips_payload_without_content() -> None:
    client = TestClient(app)

    response = client.post(
        "/webhooks/chatwoot",
        json={
            "event": "conversation_updated",
            "message_type": "incoming",
        },
    )

    assert response.status_code == 200
    assert response.json()["processed"] is False
    assert response.json()["reason"] == "No message content found in webhook payload."
