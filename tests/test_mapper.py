from ai_helpdesk.triage.mapper import normalize_llm_category
from ai_helpdesk.triage.taxonomy import TriageCategory


def test_normalizes_exact_category() -> None:
    assert normalize_llm_category("account_access") == TriageCategory.ACCOUNT_ACCESS


def test_normalizes_mixed_case_category() -> None:
    assert normalize_llm_category("Account_Access") == TriageCategory.ACCOUNT_ACCESS


def test_normalizes_sentence_response() -> None:
    assert (
        normalize_llm_category("The best category is technical support.")
        == TriageCategory.TECHNICAL_SUPPORT
    )


def test_normalizes_bug_alias() -> None:
    assert normalize_llm_category("This is an error issue.") == TriageCategory.BUG_REPORT


def test_unknown_response_defaults_to_general() -> None:
    assert normalize_llm_category("I am not sure.") == TriageCategory.GENERAL
