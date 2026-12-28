"""Strict status workflow for shop fault tickets."""

from __future__ import annotations

from app.constants import ALLOWED_TRANSITIONS, NOTE_MAX, NOTE_MIN, STATUS_LABELS, STATUSES


class WorkflowError(ValueError):
    """Raised when a status change is not allowed."""


def _label(status: str) -> str:
    return STATUS_LABELS.get(status, status)


def validate_note(note: str | None, *, required: bool, field_name: str) -> str | None:
    cleaned = (note or "").strip()
    if not cleaned:
        if required:
            raise WorkflowError(f"{field_name} is required.")
        return None
    if len(cleaned) < NOTE_MIN:
        raise WorkflowError(f"{field_name} must be at least {NOTE_MIN} characters.")
    if len(cleaned) > NOTE_MAX:
        raise WorkflowError(f"{field_name} must be {NOTE_MAX} characters or fewer.")
    return cleaned


def allowed_next_statuses(current_status: str) -> tuple[str, ...]:
    return ALLOWED_TRANSITIONS.get(current_status, ())


def describe_allowed(current_status: str) -> str:
    nxt = allowed_next_statuses(current_status)
    if not nxt:
        return "no further status changes"
    labels = [_label(status) for status in nxt]
    if current_status == "resolved":
        return "reopen (back to Open) with a note"
    return " or ".join(labels)


def validate_transition(
    current_status: str,
    new_status: str,
    *,
    resolution_notes: str | None = None,
    reopen_note: str | None = None,
) -> dict[str, str | None]:
    """Validate a status change and return cleaned notes.

    Raises WorkflowError with a clear message when the jump is not allowed.
    """
    if current_status not in STATUSES:
        raise WorkflowError(f"Current status '{current_status}' is not recognised.")

    requested = (new_status or "").strip()
    if requested not in STATUSES:
        allowed = describe_allowed(current_status)
        raise WorkflowError(
            f"'{requested or new_status}' is not a valid status. "
            f"From {_label(current_status)}, the next allowed step is {allowed}."
        )

    if requested == current_status:
        raise WorkflowError(
            f"This issue is already {_label(current_status)}. "
            f"The next allowed step is {describe_allowed(current_status)}."
        )

    allowed = allowed_next_statuses(current_status)
    if requested not in allowed:
        raise WorkflowError(
            f"Cannot move from {_label(current_status)} to {_label(requested)}. "
            f"The next allowed step is {describe_allowed(current_status)}."
        )

    cleaned_resolution = None
    cleaned_reopen = None

    if current_status == "in_progress" and requested == "resolved":
        cleaned_resolution = validate_note(
            resolution_notes,
            required=True,
            field_name="Resolution notes",
        )
    elif current_status == "resolved" and requested == "open":
        cleaned_reopen = validate_note(
            reopen_note,
            required=True,
            field_name="A reopen note",
        )

    return {
        "resolution_notes": cleaned_resolution,
        "reopen_note": cleaned_reopen,
    }
