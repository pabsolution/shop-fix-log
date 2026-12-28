"""Input validation for new fault reports."""

from __future__ import annotations

from app.constants import (
    CATEGORIES,
    CATEGORY_LABELS,
    DESCRIPTION_MAX,
    DESCRIPTION_MIN,
    PRIORITIES,
    PRIORITY_LABELS,
    REPORTER_MAX,
    REPORTER_MIN,
    TITLE_MAX,
    TITLE_MIN,
)


class ValidationError(ValueError):
    """Raised when a fault report fails validation."""

    def __init__(self, errors: dict[str, str]):
        self.errors = errors
        super().__init__("; ".join(errors.values()))


def _clean(value: str | None) -> str:
    return (value or "").strip()


def validate_issue_payload(payload: dict) -> dict[str, str]:
    errors: dict[str, str] = {}

    title = _clean(payload.get("title"))
    if not title:
        errors["title"] = "Please enter a short title for the fault."
    elif len(title) < TITLE_MIN:
        errors["title"] = f"Title must be at least {TITLE_MIN} characters."
    elif len(title) > TITLE_MAX:
        errors["title"] = f"Title must be {TITLE_MAX} characters or fewer."

    category = _clean(payload.get("category"))
    if category not in CATEGORIES:
        allowed = ", ".join(CATEGORY_LABELS[c] for c in CATEGORIES)
        errors["category"] = f"Please choose a category: {allowed}."

    priority = _clean(payload.get("priority"))
    if priority not in PRIORITIES:
        allowed = ", ".join(PRIORITY_LABELS[p] for p in PRIORITIES)
        errors["priority"] = f"Please choose a priority: {allowed}."

    reporter_name = _clean(payload.get("reporter_name"))
    if not reporter_name:
        errors["reporter_name"] = "Please enter your name so the team knows who reported this."
    elif len(reporter_name) < REPORTER_MIN:
        errors["reporter_name"] = f"Name must be at least {REPORTER_MIN} characters."
    elif len(reporter_name) > REPORTER_MAX:
        errors["reporter_name"] = f"Name must be {REPORTER_MAX} characters or fewer."

    description = _clean(payload.get("description"))
    if not description:
        errors["description"] = "Please describe what happened, even in a couple of sentences."
    elif len(description) < DESCRIPTION_MIN:
        errors["description"] = f"Description must be at least {DESCRIPTION_MIN} characters."
    elif len(description) > DESCRIPTION_MAX:
        errors["description"] = f"Description must be {DESCRIPTION_MAX} characters or fewer."

    if errors:
        raise ValidationError(errors)

    return {
        "title": title,
        "category": category,
        "priority": priority,
        "reporter_name": reporter_name,
        "description": description,
    }
