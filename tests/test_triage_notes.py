from ai_helpdesk.triage.notes import format_private_triage_note
from ai_helpdesk.triage.taxonomy import TriageCategory, TriagePriority, TriageResult


def test_format_private_triage_note() -> None:
    result = TriageResult(
        category=TriageCategory.ACCOUNT_ACCESS,
        priority=TriagePriority.NORMAL,
        confidence=0.91,
        reason="Matched login keyword.",
    )

    note = format_private_triage_note(result)

    assert "AI triage result" in note
    assert "account_access" in note
    assert "normal" in note
    assert "0.91" in note
    assert "Matched login keyword." in note
