"""Shared labels and allowed values for Shop Fix Log."""

CATEGORIES = ("card_machine", "printer", "wifi", "till", "other")
PRIORITIES = ("low", "medium", "high")
STATUSES = ("open", "in_progress", "resolved")

CATEGORY_LABELS = {
    "card_machine": "Card machine",
    "printer": "Receipt printer",
    "wifi": "Wi-Fi",
    "till": "Till",
    "other": "Other",
}

PRIORITY_LABELS = {
    "low": "Low",
    "medium": "Medium",
    "high": "High",
}

STATUS_LABELS = {
    "open": "Open",
    "in_progress": "In progress",
    "resolved": "Resolved",
}

# Strict workflow: open → in_progress → resolved, with reopen from resolved → open.
ALLOWED_TRANSITIONS = {
    "open": ("in_progress",),
    "in_progress": ("resolved",),
    "resolved": ("open",),
}

TITLE_MIN = 3
TITLE_MAX = 120
REPORTER_MIN = 2
REPORTER_MAX = 80
DESCRIPTION_MIN = 10
DESCRIPTION_MAX = 1000
NOTE_MIN = 5
NOTE_MAX = 1000
