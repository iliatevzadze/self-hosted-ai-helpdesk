# The Self-Hosted AI Help Desk & Auto-Triage Stack

A self-hosted customer support automation system that connects Chatwoot, FastAPI and a local Ollama LLM to automatically triage incoming customer messages and create private AI notes for support agents.

This project was built as a portfolio-grade engineering project to demonstrate real-world infrastructure, backend automation, API integration, webhook reliability, local AI usage and support operations thinking.

---

## Why I Created This Project

Customer support teams often deal with repetitive, urgent and unclear customer messages. In real operations, agents need to quickly understand:

- What the customer is asking about
- Whether the issue is billing, technical, account-related, a bug report or a general request
- How urgent the message is
- What context should be visible to the support agent before replying

Most AI support tools depend on third-party SaaS platforms or external AI APIs. I wanted to build a private, self-hosted version of this workflow where customer messages can be processed locally without depending on a paid AI API.

The goal was to create a realistic help desk automation stack that could receive live customer messages, classify them with a local AI model and write useful internal notes directly into the support conversation.

This project reflects the kind of work I enjoy most: combining operations, automation, backend development, infrastructure and practical AI into one working system.

---

## Operating System Used

This project was built and tested on:

- Ubuntu Linux
- Docker Engine
- Python virtual environment
- Local terminal-based development workflow

The development environment was intentionally kept close to a real self-hosted server setup instead of relying only on cloud-managed services.

---

## Platforms, Tools and Programs Used

### Core Application Stack

- Chatwoot — self-hosted customer support platform
- FastAPI — Python backend API and webhook receiver
- Ollama — local LLM runtime
- Docker Compose — local infrastructure orchestration
- PostgreSQL — Chatwoot database
- Redis — Chatwoot background job dependency
- Cloudflare Tunnel — public webhook delivery during local development

### Development Tools

- Python
- Uvicorn
- httpx
- Pydantic
- pydantic-settings
- Pytest
- Ruff
- Git
- GitHub
- Linux terminal

### AI Model Runtime

The project uses Ollama locally instead of a third-party AI API. This allows the triage layer to run on the local machine and keeps the architecture suitable for privacy-focused experimentation.

---

## What the Project Does

The system listens for new customer messages from Chatwoot and automatically creates a private internal note for support agents.

When a customer sends a message, the workflow is:

1. Chatwoot receives the customer message.
2. Chatwoot sends a webhook event to the FastAPI service.
3. FastAPI validates the webhook payload.
4. The system checks whether the message is a real incoming customer message.
5. The message is triaged using a rule-based classifier and a local Ollama LLM.
6. The result is converted into a structured support note.
7. FastAPI sends the note back to Chatwoot through the Chatwoot API.
8. The note appears privately inside the conversation for support agents.

The customer does not see the AI note. It is created only as internal context for the support team.

---

## Design Scope

The visual interface was intentionally left close to Chatwoot’s default minimal design. The focus of this project is backend automation, infrastructure, webhook reliability, local AI triage and support workflow design rather than custom UI styling.

Because the UI layer is separate from the automation layer, the visual design can be customized later without changing the core triage system.

---

## Architecture Overview

```text
Customer Message
       |
       v
Chatwoot Inbox
       |
       v
Chatwoot Webhook
       |
       v
FastAPI Webhook Receiver
       |
       v
Message Validation & Filtering
       |
       v
Triage Service
   |           |
   |           v
   |      Ollama Local LLM
   |
   v
Rule-Based Fallback Logic
       |
       v
Structured Triage Result
       |
       v
Chatwoot API Client
       |
       v
Private AI Note in Chatwoot
```

---

## How It Is Made

The project is split into clear layers so each part has a focused responsibility.

### Infrastructure Layer

Chatwoot runs locally using Docker Compose. The stack includes the services needed for Chatwoot to work, including PostgreSQL and Redis.

The Docker setup is kept under:

```text
infra/chatwoot/
```

This keeps infrastructure separate from application code.

### API Layer

FastAPI is used as the automation layer. It exposes:

- A health check endpoint
- A triage preview endpoint
- A Chatwoot webhook receiver

The webhook receiver accepts Chatwoot events, extracts the message content and identifies the related conversation.

### Triage Layer

The triage layer combines two approaches:

- Rule-based classification for reliability
- Local LLM classification through Ollama for AI-powered interpretation

This makes the system more resilient. If the local LLM is unavailable, the project can still fall back to deterministic rule-based triage.

### Chatwoot Integration Layer

The Chatwoot API client sends private notes back into the correct conversation.

The private note includes:

- Category
- Priority
- Confidence score
- Reasoning summary

This gives the support agent immediate context before replying to the customer.

### Webhook Reliability Layer

Webhook delivery was hardened so Chatwoot receives a fast HTTP response while the AI triage work runs in the background.

This prevents long AI processing times from causing Chatwoot webhook timeout failures.

---

## Features

### Incoming Message Detection

The webhook receiver filters Chatwoot events and processes only real incoming customer messages.

It skips:

- Private notes
- Outgoing agent messages
- Non-message events
- Payloads with no message content

### AI-Powered Triage

Incoming customer messages are categorized into support-related groups such as:

- Billing
- Technical support
- Account access
- Bug report
- General request

### Priority Detection

The system assigns a support priority so agents can understand urgency faster.

### Private Agent Notes

The AI triage result is written back into Chatwoot as a private note. This means the support team can see the analysis, but the customer cannot.

### Local LLM Support

The project uses Ollama, allowing the AI workflow to run locally instead of depending on external AI APIs.

### Rule-Based Fallback

If the LLM request fails, the system can still classify the message using local rules.

### Fast Webhook Response

The webhook endpoint returns quickly and performs slower triage work in the background.

This is important because webhook providers often expect a fast response.

### Test Coverage

The project includes automated tests for core webhook behavior, message filtering and triage flow.

### Linting

Ruff is used to keep the Python code clean and consistent.

### Secret Safety

Environment variables are used for sensitive configuration. Local `.env` files are ignored by Git and are not committed to the repository.

---

## Example AI Private Note

```text
🤖 AI triage result

Category: account_access
Priority: normal
Confidence: 0.90

Reason:
The customer is unable to access their account after a password reset.
```

---

## Local Development Setup

### 1. Create and activate a Python virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install the project

```bash
pip install -e ".[dev]"
```

### 3. Configure environment variables

Copy the example environment file:

```bash
cp .env.example .env
```

Then configure the required local values for Chatwoot and Ollama.

Sensitive values such as API tokens should stay only inside `.env`.

### 4. Start Chatwoot

```bash
cd infra/chatwoot
docker compose up -d
```

### 5. Start the FastAPI app

From the project root:

```bash
uvicorn ai_helpdesk.api.main:app --host 0.0.0.0 --port 8088
```

### 6. Run tests

```bash
pytest
```

### 7. Run linting

```bash
ruff check app tests
```

---

## Security Notes

This project intentionally avoids committing local secrets.

Ignored files include:

- `.env`
- `infra/chatwoot/.env`
- Python virtual environment files
- cache files
- local build artifacts

API tokens and webhook secrets should be created locally and rotated if accidentally exposed.

For production use, the background task system should be replaced with a durable queue such as Celery, RQ or another production-grade worker system.

---

## What This Project Demonstrates

This project demonstrates practical experience with:

- Self-hosted infrastructure
- Docker Compose
- Backend API development
- Webhook integration
- Third-party API integration
- Local AI model orchestration
- Customer support automation
- Secure configuration management
- Test-driven backend behavior
- Linux-based development workflow
- Git and GitHub project delivery

It also demonstrates product thinking: the goal is not just to call an AI model, but to create a useful support workflow that helps agents work faster while keeping customer-facing communication human-controlled.

---

## Current Status

The project currently supports local end-to-end AI triage between Chatwoot, FastAPI and Ollama.

A customer message can be received in Chatwoot, sent to the FastAPI webhook, classified by the triage service and written back into the conversation as a private AI note.

---

## Future Improvements

Potential future improvements include:

- Durable background job queue
- Persistent triage history
- Admin dashboard
- Multi-inbox support
- More advanced priority scoring
- Suggested response drafts
- Vector search over previous support conversations
- Production deployment guide
- CI workflow for tests and linting
- Optional custom UI layer or branded support interface

---

## Summary

This project is a complete local AI support automation stack built with real operational constraints in mind.

It combines a self-hosted help desk, a Python automation layer and a local LLM runtime into a working system that can assist support agents without exposing customer conversations to external AI APIs.
