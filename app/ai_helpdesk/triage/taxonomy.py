from enum import StrEnum

from pydantic import BaseModel, Field


class TriageCategory(StrEnum):
    """Supported help desk triage categories."""

    BILLING = "billing"
    TECHNICAL_SUPPORT = "technical_support"
    ACCOUNT_ACCESS = "account_access"
    BUG_REPORT = "bug_report"
    GENERAL = "general"


class TriagePriority(StrEnum):
    """Supported ticket priority levels."""

    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


class TriageResult(BaseModel):
    """Structured result returned by the triage layer."""

    category: TriageCategory
    priority: TriagePriority = TriagePriority.NORMAL
    confidence: float = Field(ge=0.0, le=1.0)
    reason: str


_CATEGORY_KEYWORDS: dict[TriageCategory, tuple[str, ...]] = {
    TriageCategory.BILLING: (
        "invoice",
        "billing",
        "payment",
        "charged",
        "refund",
        "subscription",
        "renewal",
    ),
    TriageCategory.TECHNICAL_SUPPORT: (
        "setup",
        "configure",
        "configuration",
        "install",
        "integration",
        "dns",
        "smtp",
        "imap",
        "api",
    ),
    TriageCategory.ACCOUNT_ACCESS: (
        "login",
        "log in",
        "password",
        "reset password",
        "2fa",
        "two factor",
        "locked out",
        "cannot access",
    ),
    TriageCategory.BUG_REPORT: (
        "bug",
        "error",
        "crash",
        "broken",
        "not working",
        "failed",
        "exception",
        "500",
    ),
}


_URGENT_KEYWORDS: tuple[str, ...] = (
    "urgent",
    "critical",
    "down",
    "outage",
    "production",
    "cannot work",
    "blocked",
)


def classify_with_rules(message: str) -> TriageResult:
    """Classify a help desk message using deterministic keyword rules."""

    normalized_message = message.strip().lower()

    if not normalized_message:
        return TriageResult(
            category=TriageCategory.GENERAL,
            priority=TriagePriority.LOW,
            confidence=0.4,
            reason="Empty message; defaulted to general.",
        )

    priority = (
        TriagePriority.URGENT
        if any(keyword in normalized_message for keyword in _URGENT_KEYWORDS)
        else TriagePriority.NORMAL
    )

    for category, keywords in _CATEGORY_KEYWORDS.items():
        matched_keywords = [keyword for keyword in keywords if keyword in normalized_message]

        if matched_keywords:
            return TriageResult(
                category=category,
                priority=priority,
                confidence=0.8,
                reason=f"Matched keyword(s): {', '.join(matched_keywords)}.",
            )

    return TriageResult(
        category=TriageCategory.GENERAL,
        priority=priority,
        confidence=0.5,
        reason="No category-specific keywords matched.",
    )
