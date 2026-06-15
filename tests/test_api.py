from fastapi.testclient import TestClient

from ai_helpdesk.api.main import app, get_triage_service
from ai_helpdesk.triage.taxonomy import TriageCategory, TriagePriority, TriageResult


class FakeTriageService:
    async def triage_message(self, message: str) -> TriageResult:
        return TriageResult(
            category=TriageCategory.ACCOUNT_ACCESS,
            priority=TriagePriority.NORMAL,
            confidence=0.95,
            reason=f"Fake triage response for: {message}",
        )


def test_health_endpoint() -> None:
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_triage_preview_endpoint() -> None:
    app.dependency_overrides[get_triage_service] = lambda: FakeTriageService()
    client = TestClient(app)

    try:
        response = client.post(
            "/triage/preview",
            json={"message": "I cannot log in after resetting my password."},
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json()["category"] == "account_access"
    assert response.json()["priority"] == "normal"
    assert response.json()["confidence"] == 0.95
