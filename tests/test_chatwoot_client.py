import httpx
import pytest

from ai_helpdesk.core.chatwoot import ChatwootClient
from ai_helpdesk.core.config import Settings


@pytest.mark.anyio
async def test_chatwoot_client_creates_private_note() -> None:
    async def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/v1/accounts/1/conversations/42/messages"
        assert request.headers["api_access_token"] == "test-token"

        payload = request.read().decode()
        assert "AI triage" in payload
        assert "private" in payload

        return httpx.Response(
            200,
            json={
                "id": 123,
                "content": "AI triage note",
                "message_type": "outgoing",
                "private": True,
            },
        )

    settings = Settings(
        chatwoot_base_url="http://testserver",
        chatwoot_account_id=1,
        chatwoot_api_access_token="test-token",
    )

    client = ChatwootClient(settings)
    client._client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        base_url=settings.chatwoot_base_url,
        headers={"api_access_token": "test-token"},
    )

    try:
        result = await client.create_private_note(
            conversation_id=42,
            content="AI triage note",
        )
    finally:
        await client.close()

    assert result.id == 123
    assert result.private is True


@pytest.mark.anyio
async def test_chatwoot_client_requires_account_id() -> None:
    settings = Settings(
        chatwoot_base_url="http://testserver",
        chatwoot_account_id=None,
        chatwoot_api_access_token="test-token",
    )

    client = ChatwootClient(settings)

    try:
        with pytest.raises(ValueError, match="account ID"):
            await client.create_private_note(conversation_id=42, content="Test")
    finally:
        await client.close()


@pytest.mark.anyio
async def test_chatwoot_client_requires_api_token() -> None:
    settings = Settings(
        chatwoot_base_url="http://testserver",
        chatwoot_account_id=1,
        chatwoot_api_access_token=None,
    )

    client = ChatwootClient(settings)

    try:
        with pytest.raises(ValueError, match="API access token"):
            await client.create_private_note(conversation_id=42, content="Test")
    finally:
        await client.close()
