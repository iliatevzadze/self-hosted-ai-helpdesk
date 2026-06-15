from collections.abc import AsyncIterator

import httpx
from fastapi import Depends, FastAPI
from pydantic import BaseModel, Field

from ai_helpdesk.api.schemas import ChatwootWebhookPayload, ChatwootWebhookResponse
from ai_helpdesk.core.chatwoot import ChatwootClient
from ai_helpdesk.core.config import get_settings
from ai_helpdesk.core.ollama import OllamaClient
from ai_helpdesk.triage.notes import format_private_triage_note
from ai_helpdesk.triage.service import TriageService
from ai_helpdesk.triage.taxonomy import TriageResult


class HealthResponse(BaseModel):
    """Health response for uptime checks."""

    status: str
    app_name: str
    environment: str


class TriagePreviewRequest(BaseModel):
    """Request body for local triage preview."""

    message: str = Field(min_length=1)


async def get_triage_service() -> AsyncIterator[TriageService]:
    """Build a triage service for a single request."""

    settings = get_settings()
    ollama_client = OllamaClient(settings)

    try:
        yield TriageService(ollama_client)
    finally:
        await ollama_client.close()


async def get_chatwoot_client() -> AsyncIterator[ChatwootClient]:
    """Build a Chatwoot client for a single request."""

    settings = get_settings()
    chatwoot_client = ChatwootClient(settings)

    try:
        yield chatwoot_client
    finally:
        await chatwoot_client.close()


def create_app() -> FastAPI:
    """Create the FastAPI application."""

    app = FastAPI(
        title="Self-Hosted AI Helpdesk API",
        version="0.1.0",
        description="Local API layer connecting Chatwoot, Ollama, and triage automation.",
    )

    @app.get("/health", response_model=HealthResponse)
    async def health() -> HealthResponse:
        settings = get_settings()

        return HealthResponse(
            status="ok",
            app_name=settings.app_name,
            environment=settings.environment,
        )

    @app.post("/triage/preview", response_model=TriageResult)
    async def triage_preview(
        payload: TriagePreviewRequest,
        triage_service: TriageService = Depends(get_triage_service),
    ) -> TriageResult:
        return await triage_service.triage_message(payload.message)

    @app.post("/webhooks/chatwoot", response_model=ChatwootWebhookResponse)
    async def chatwoot_webhook(
        payload: ChatwootWebhookPayload,
        triage_service: TriageService = Depends(get_triage_service),
        chatwoot_client: ChatwootClient = Depends(get_chatwoot_client),
    ) -> ChatwootWebhookResponse:
        message_content = payload.extract_message_content()
        conversation_id = payload.extract_conversation_id()

        if not message_content:
            return ChatwootWebhookResponse(
                processed=False,
                event=payload.event,
                extracted_message="",
                conversation_id=conversation_id,
                triage=None,
                private_note_created=False,
                reason="No message content found in webhook payload.",
            )

        triage_result = await triage_service.triage_message(message_content)

        private_note_created = False
        if conversation_id is not None:
            private_note_content = format_private_triage_note(triage_result)

            try:
                await chatwoot_client.create_private_note(
                    conversation_id=conversation_id,
                    content=private_note_content,
                )
                private_note_created = True
            except (ValueError, httpx.HTTPError):
                private_note_created = False

        return ChatwootWebhookResponse(
            processed=True,
            event=payload.event,
            extracted_message=message_content,
            conversation_id=conversation_id,
            triage=triage_result.model_dump(mode="json"),
            private_note_created=private_note_created,
            reason="Webhook message triaged successfully.",
        )

    return app


app = create_app()
