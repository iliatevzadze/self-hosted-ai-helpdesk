from ai_helpdesk.triage.taxonomy import (
    TriageCategory,
    TriagePriority,
    classify_with_rules,
)


def test_classifies_account_access_message() -> None:
    result = classify_with_rules("I cannot log in after resetting my password.")

    assert result.category == TriageCategory.ACCOUNT_ACCESS
    assert result.priority == TriagePriority.NORMAL
    assert result.confidence == 0.8


def test_classifies_billing_message() -> None:
    result = classify_with_rules("I was charged twice on my latest invoice.")

    assert result.category == TriageCategory.BILLING


def test_classifies_urgent_bug_report() -> None:
    result = classify_with_rules("Production is down because the app returns a 500 error.")

    assert result.category == TriageCategory.BUG_REPORT
    assert result.priority == TriagePriority.URGENT


def test_empty_message_defaults_to_general_low_priority() -> None:
    result = classify_with_rules("   ")

    assert result.category == TriageCategory.GENERAL
    assert result.priority == TriagePriority.LOW
