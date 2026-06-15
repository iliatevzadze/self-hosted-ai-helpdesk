from typing import Any

import httpx
from pydantic import BaseModel

from ai_helpdesk.core.config import Settings


class ChatwootMessageResponse(BaseModel):
    """Subset of a Chatwoot message response."""

    id: int | None = None
    content: str | None = None
    message_type: int | str | None = None
    private: bool | None = None


class ChatwootClient:
    """Small async client for Chatwoot API write-back actions."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = httpx.AsyncClient(
            base_url=settings.chatwoot_base_url,
            timeout=settings.request_timeout_seconds,
            headers=self._build_headers(settings),
        )

    async def close(self) -> None:
        """Close the underlying HTTP client."""
        await self._client.aclose()

    async def create_private_note(
        self,
        *,
        conversation_id: int,
        content: str,
    ) -> ChatwootMessageResponse:
        """Create a private internal note on a Chatwoot conversation."""

        if self._settings.chatwoot_account_id is None:
            raise ValueError("Chatwoot account ID is not configured.")

        if not self._settings.chatwoot_api_access_token:
            raise ValueError("Chatwoot API access token is not configured.")

        endpoint = (
            f"/api/v1/accounts/{self._settings.chatwoot_account_id}"
            f"/conversations/{conversation_id}/messages"
        )

        payload: dict[str, Any] = {
            "content": content,
            "message_type": "outgoing",
            "private": True,
            "content_type": "text",
        }

        response = await self._client.post(endpoint, json=payload)
        response.raise_for_status()

        return ChatwootMessageResponse.model_validate(response.json())

    @staticmethod
    def _build_headers(settings: Settings) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}

        if settings.chatwoot_api_access_token:
            headers["api_access_token"] = settings.chatwoot_api_access_token

        return headers
