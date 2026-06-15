from ai_helpdesk.triage.taxonomy import TriageResult


def format_private_triage_note(result: TriageResult) -> str:
    """Format a Chatwoot private note for internal AI triage visibility."""

    return (
        "🤖 AI triage result\n\n"
        f"- Category: {result.category.value}\n"
        f"- Priority: {result.priority.value}\n"
        f"- Confidence: {result.confidence:.2f}\n"
        f"- Reason: {result.reason}"
    )
