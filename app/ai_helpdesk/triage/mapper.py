import re

from ai_helpdesk.triage.taxonomy import TriageCategory


_CATEGORY_ALIASES: dict[TriageCategory, tuple[str, ...]] = {
    TriageCategory.BILLING: (
        "billing",
        "bill",
        "invoice",
        "payment",
        "payments",
        "refund",
    ),
    TriageCategory.TECHNICAL_SUPPORT: (
        "technical_support",
        "technical support",
        "tech support",
        "support",
        "technical",
    ),
    TriageCategory.ACCOUNT_ACCESS: (
        "account_access",
        "account access",
        "login",
        "log in",
        "password",
        "authentication",
        "auth",
    ),
    TriageCategory.BUG_REPORT: (
        "bug_report",
        "bug report",
        "bug",
        "error",
        "issue",
        "defect",
    ),
    TriageCategory.GENERAL: (
        "general",
        "other",
        "misc",
        "unknown",
    ),
}


def normalize_llm_category(raw_response: str) -> TriageCategory:
    """Normalize a free-form LLM response into a supported triage category."""

    normalized = _normalize_text(raw_response)

    for category, aliases in _CATEGORY_ALIASES.items():
        if category.value in normalized:
            return category

        for alias in aliases:
            if _normalize_text(alias) in normalized:
                return category

    return TriageCategory.GENERAL


def _normalize_text(value: str) -> str:
    """Lowercase and normalize punctuation/spacing for safer matching."""

    lowered = value.strip().lower()
    replaced = re.sub(r"[^a-z0-9]+", "_", lowered)
    collapsed = re.sub(r"_+", "_", replaced)
    return collapsed.strip("_")
