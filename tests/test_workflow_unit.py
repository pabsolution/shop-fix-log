import pytest

from app.workflow import WorkflowError, validate_transition


def test_validate_transition_allows_happy_path():
    assert validate_transition("open", "in_progress")["resolution_notes"] is None
    notes = validate_transition(
        "in_progress",
        "resolved",
        resolution_notes="Restarted the card machine.",
    )
    assert notes["resolution_notes"] == "Restarted the card machine."
    reopen = validate_transition(
        "resolved",
        "open",
        reopen_note="The fault came back after lunch.",
    )
    assert reopen["reopen_note"] == "The fault came back after lunch."


def test_validate_transition_rejects_skip_and_unknown_status():
    with pytest.raises(WorkflowError, match="Cannot move from Open to Resolved"):
        validate_transition("open", "resolved", resolution_notes="Skipping the queue.")

    with pytest.raises(WorkflowError, match="not a valid status"):
        validate_transition("open", "closed")
