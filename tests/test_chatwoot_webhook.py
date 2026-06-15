from fastapi.testclient import TestClient

from ai_helpdesk.api import main as api_main


class BackgroundCallRecorder:
    def __init__(self) -> None:
        self.calls: list[tuple[str, int]] = []

    def __call__(self, *, message_content: str, conversation_id: int) -> None:
        self.calls.append((message_content, conversation_id))


def test_chatwoot_webhook_accepts_top_level_content_for_background_triage(
    monkeypatch,
) -> None:
    recorder = BackgroundCallRecorder()
    monkeypatch.setattr(api_main, "schedule_chatwoot_triage", recorder)

    client = TestClient(api_main.app)

    response = client.post(
        "/webhooks/chatwoot",
        json={
            "event": "message_created",
            "content": "I cannot log in after resetting my password.",
            "message_type": "incoming",
            "conversation": {"id": 42},
        },
    )

    assert response.status_code == 200
    body = response.json()

    assert body["processed"] is True
    assert body["event"] == "message_created"
    assert body["extracted_message"] == "I cannot log in after resetting my password."
    assert body["conversation_id"] == 42
    assert body["triage"] is None
    assert body["private_note_created"] is False
    assert body["reason"] == "Webhook accepted. Triage note will be created in the background."
    assert recorder.calls == [("I cannot log in after resetting my password.", 42)]


def test_chatwoot_webhook_accepts_nested_message_content_for_background_triage(
    monkeypatch,
) -> None:
    recorder = BackgroundCallRecorder()
    monkeypatch.setattr(api_main, "schedule_chatwoot_triage", recorder)

    client = TestClient(api_main.app)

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

    assert response.status_code == 200
    body = response.json()

    assert body["processed"] is True
    assert body["conversation_id"] == 43
    assert body["triage"] is None
    assert body["private_note_created"] is False
    assert recorder.calls == [("I cannot log in after resetting my password.", 43)]


def test_chatwoot_webhook_skips_payload_without_content(monkeypatch) -> None:
    recorder = BackgroundCallRecorder()
    monkeypatch.setattr(api_main, "schedule_chatwoot_triage", recorder)

    client = TestClient(api_main.app)

    response = client.post(
        "/webhooks/chatwoot",
        json={
            "event": "message_created",
            "message_type": "incoming",
        },
    )

    assert response.status_code == 200
    assert response.json()["processed"] is False
    assert response.json()["reason"] == "No message content found in webhook payload."
    assert recorder.calls == []


def test_chatwoot_webhook_skips_private_notes(monkeypatch) -> None:
    recorder = BackgroundCallRecorder()
    monkeypatch.setattr(api_main, "schedule_chatwoot_triage", recorder)

    client = TestClient(api_main.app)

    response = client.post(
        "/webhooks/chatwoot",
        json={
            "event": "message_created",
            "message_type": "outgoing",
            "content": "Internal note from AI.",
            "private": True,
            "conversation": {"id": 42},
        },
    )

    assert response.status_code == 200
    body = response.json()

    assert body["processed"] is False
    assert body["private_note_created"] is False
    assert body["reason"] == "Webhook event is not an incoming customer message."
    assert recorder.calls == []
