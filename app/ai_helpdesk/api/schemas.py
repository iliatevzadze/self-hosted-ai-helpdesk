from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ChatwootWebhookPayload(BaseModel):
    """Flexible Chatwoot webhook payload.

    Chatwoot webhook payloads can contain many fields depending on the event type.
    We only require the fields needed for triage and keep the rest available.
    """

    model_config = ConfigDict(extra="allow")

    event: str | None = None
    content: str | None = None
    message_type: str | None = None
    conversation: dict[str, Any] | None = None
    message: dict[str, Any] | None = None

    def extract_message_content(self) -> str:
        """Extract message content from common Chatwoot webhook shapes."""

        if self.content:
            return self.content.strip()

        if self.message and isinstance(self.message.get("content"), str):
            return self.message["content"].strip()

        return ""

    def extract_conversation_id(self) -> int | None:
        """Extract the Chatwoot conversation ID from common webhook shapes."""

        if self.conversation and isinstance(self.conversation.get("id"), int):
            return self.conversation["id"]

        if self.message and isinstance(self.message.get("conversation_id"), int):
            return self.message["conversation_id"]

        return None


class ChatwootWebhookResponse(BaseModel):
    """Response returned after processing a Chatwoot webhook."""

    processed: bool
    event: str | None = None
    extracted_message: str = Field(default="")
    conversation_id: int | None = None
    triage: dict[str, Any] | None = None
    private_note_created: bool = False
    reason: str
