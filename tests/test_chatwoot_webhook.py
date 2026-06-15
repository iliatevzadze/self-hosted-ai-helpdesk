from fastapi.testclient import TestClient

from ai_helpdesk.api.main import app, get_chatwoot_client, get_triage_service
from ai_helpdesk.triage.taxonomy import TriageCategory, TriagePriority, TriageResult


class FakeTriageService:
    async def triage_message(self, message: str) -> TriageResult:
        return TriageResult(
            category=TriageCategory.ACCOUNT_ACCESS,
            priority=TriagePriority.NORMAL,
            confidence=0.91,
            reason=f"Fake webhook triage for: {message}",
        )


class FakeChatwootClient:
    def __init__(self) -> None:
        self.notes: list[tuple[int, str]] = []

    async def create_private_note(self, *, conversation_id: int, content: str) -> object:
        self.notes.append((conversation_id, content))
        return object()


def test_chatwoot_webhook_triages_top_level_content() -> None:
    fake_chatwoot = FakeChatwootClient()
    app.dependency_overrides[get_triage_service] = lambda: FakeTriageService()
    app.dependency_overrides[get_chatwoot_client] = lambda: fake_chatwoot
    client = TestClient(app)

    try:
        response = client.post(
            "/webhooks/chatwoot",
            json={
                "event": "message_created",
                "content": "I cannot log in after resetting my password.",
                "message_type": "incoming",
                "conversation": {"id": 42},
            },
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    body = response.json()

    assert body["processed"] is True
    assert body["event"] == "message_created"
    assert body["extracted_message"] == "I cannot log in after resetting my password."
    assert body["conversation_id"] == 42
    assert body["triage"]["category"] == "account_access"
    assert body["private_note_created"] is True
    assert fake_chatwoot.notes
    assert fake_chatwoot.notes[0][0] == 42
    assert "AI triage result" in fake_chatwoot.notes[0][1]


def test_chatwoot_webhook_triages_nested_message_content() -> None:
    fake_chatwoot = FakeChatwootClient()
    app.dependency_overrides[get_triage_service] = lambda: FakeTriageService()
    app.dependency_overrides[get_chatwoot_client] = lambda: fake_chatwoot
    client = TestClient(app)

    try:
        response = client.post(
            "/webhooks/chatwoot",
            json={
                "event": "message_created",
                "message": {
                    "content": "I cannot log in after resetting my password.",
                    "conversation_id": 43,
                },
            },
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json()["processed"] is True
    assert response.json()["conversation_id"] == 43
    assert response.json()["private_note_created"] is True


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
