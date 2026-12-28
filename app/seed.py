"""Made-up demo faults for Harbour Lane Coffee. Not real workplace outages."""

from __future__ import annotations

from datetime import datetime, timedelta

from app.database import insert_seed_issue, issue_count
from app.timeutil import to_iso, utc_now


def _ago(now: datetime, **kwargs) -> str:
    return to_iso(now - timedelta(**kwargs)) or ""


def build_demo_issues(now: datetime | None = None) -> list[dict]:
    """Build demo tickets relative to the current time so the board looks current."""
    clock = now or utc_now()

    def ago(**kwargs) -> str:
        return _ago(clock, **kwargs)

    return [
        {
            "title": "Card machine freezes on contactless",
            "category": "card_machine",
            "priority": "high",
            "reporter_name": "Maya Chen",
            "description": "The front counter card machine froze twice during the lunch rush. The screen stayed on “Please wait” and customers had to pay cash.",
            "status": "open",
            "created_at": ago(hours=1, minutes=20),
            "updated_at": ago(hours=1, minutes=20),
            "resolved_at": None,
            "resolution_notes": None,
            "reopen_note": None,
            "events": [
                {
                    "from_status": None,
                    "to_status": "open",
                    "note": "Fault reported",
                    "created_at": ago(hours=1, minutes=20),
                }
            ],
        },
        {
            "title": "Receipt printer jams after every few tickets",
            "category": "printer",
            "priority": "medium",
            "reporter_name": "Owen Blake",
            "description": "The till printer is chewing the paper. We reloaded the roll twice this morning and it jammed again before the 11am orders.",
            "status": "in_progress",
            "created_at": ago(hours=3, minutes=10),
            "updated_at": ago(hours=2, minutes=5),
            "resolved_at": None,
            "resolution_notes": None,
            "reopen_note": None,
            "events": [
                {
                    "from_status": None,
                    "to_status": "open",
                    "note": "Fault reported",
                    "created_at": ago(hours=3, minutes=10),
                },
                {
                    "from_status": "open",
                    "to_status": "in_progress",
                    "note": "Work started",
                    "created_at": ago(hours=2, minutes=5),
                },
            ],
        },
        {
            "title": "Guest Wi-Fi drops near the window seats",
            "category": "wifi",
            "priority": "medium",
            "reporter_name": "Priya Shah",
            "description": "Customers at the window tables keep losing the guest Wi-Fi. Staff devices on the counter still seem fine.",
            "status": "open",
            "created_at": ago(hours=5),
            "updated_at": ago(hours=5),
            "resolved_at": None,
            "resolution_notes": None,
            "reopen_note": None,
            "events": [
                {
                    "from_status": None,
                    "to_status": "open",
                    "note": "Fault reported",
                    "created_at": ago(hours=5),
                }
            ],
        },
        {
            "title": "Till drawer sticks when closing",
            "category": "till",
            "priority": "low",
            "reporter_name": "Leo Martins",
            "description": "The cash drawer needs a firm push to close. It still opens with the till key, but it is slowing down change at the counter.",
            "status": "open",
            "created_at": ago(days=1, hours=2),
            "updated_at": ago(days=1, hours=2),
            "resolved_at": None,
            "resolution_notes": None,
            "reopen_note": None,
            "events": [
                {
                    "from_status": None,
                    "to_status": "open",
                    "note": "Fault reported",
                    "created_at": ago(days=1, hours=2),
                }
            ],
        },
        {
            "title": "Back-office tablet cannot join staff Wi-Fi",
            "category": "wifi",
            "priority": "high",
            "reporter_name": "Hannah Cole",
            "description": "The stock tablet in the office says the staff network password is wrong, even after we typed it carefully from the card by the router.",
            "status": "in_progress",
            "created_at": ago(hours=6, minutes=40),
            "updated_at": ago(hours=4),
            "resolved_at": None,
            "resolution_notes": None,
            "reopen_note": None,
            "events": [
                {
                    "from_status": None,
                    "to_status": "open",
                    "note": "Fault reported",
                    "created_at": ago(hours=6, minutes=40),
                },
                {
                    "from_status": "open",
                    "to_status": "in_progress",
                    "note": "Work started",
                    "created_at": ago(hours=4),
                },
            ],
        },
        {
            "title": "Card machine printed a blank merchant copy",
            "category": "card_machine",
            "priority": "low",
            "reporter_name": "Maya Chen",
            "description": "One payment went through, but the merchant copy came out blank. We wrote the amount on a slip for the cash-up.",
            "status": "resolved",
            "created_at": ago(days=1, hours=6),
            "updated_at": ago(days=1, hours=4, minutes=15),
            "resolved_at": ago(days=1, hours=4, minutes=15),
            "resolution_notes": "Replaced the paper roll and ran a test print. Merchant copies are printing clearly again.",
            "reopen_note": None,
            "events": [
                {
                    "from_status": None,
                    "to_status": "open",
                    "note": "Fault reported",
                    "created_at": ago(days=1, hours=6),
                },
                {
                    "from_status": "open",
                    "to_status": "in_progress",
                    "note": "Work started",
                    "created_at": ago(days=1, hours=5, minutes=20),
                },
                {
                    "from_status": "in_progress",
                    "to_status": "resolved",
                    "note": "Replaced the paper roll and ran a test print. Merchant copies are printing clearly again.",
                    "created_at": ago(days=1, hours=4, minutes=15),
                },
            ],
        },
        {
            "title": "Kitchen ticket printer skipped two orders",
            "category": "printer",
            "priority": "high",
            "reporter_name": "Owen Blake",
            "description": "Two lunch tickets never printed in the kitchen. Front of house had to walk the orders through.",
            "status": "resolved",
            "created_at": ago(days=2, hours=3),
            "updated_at": ago(days=2, hours=1),
            "resolved_at": ago(days=2, hours=1),
            "resolution_notes": "Reseated the printer cable and cleared a partial jam. Printed three test tickets successfully.",
            "reopen_note": None,
            "events": [
                {
                    "from_status": None,
                    "to_status": "open",
                    "note": "Fault reported",
                    "created_at": ago(days=2, hours=3),
                },
                {
                    "from_status": "open",
                    "to_status": "in_progress",
                    "note": "Work started",
                    "created_at": ago(days=2, hours=2, minutes=10),
                },
                {
                    "from_status": "in_progress",
                    "to_status": "resolved",
                    "note": "Reseated the printer cable and cleared a partial jam. Printed three test tickets successfully.",
                    "created_at": ago(days=2, hours=1),
                },
            ],
        },
        {
            "title": "Label maker in the stock room will not power on",
            "category": "other",
            "priority": "low",
            "reporter_name": "Hannah Cole",
            "description": "The handheld label maker is dead even with fresh batteries. We can write date labels by hand for today.",
            "status": "resolved",
            "created_at": ago(days=3, hours=1),
            "updated_at": ago(days=2, hours=20),
            "resolved_at": ago(days=2, hours=20),
            "resolution_notes": "Swapped in the spare label maker from the office cupboard and ordered replacement batteries.",
            "reopen_note": None,
            "events": [
                {
                    "from_status": None,
                    "to_status": "open",
                    "note": "Fault reported",
                    "created_at": ago(days=3, hours=1),
                },
                {
                    "from_status": "open",
                    "to_status": "in_progress",
                    "note": "Work started",
                    "created_at": ago(days=2, hours=22),
                },
                {
                    "from_status": "in_progress",
                    "to_status": "resolved",
                    "note": "Swapped in the spare label maker from the office cupboard and ordered replacement batteries.",
                    "created_at": ago(days=2, hours=20),
                },
            ],
        },
    ]


def seed_if_empty(db_path=None) -> int:
    if issue_count(db_path) > 0:
        return 0
    issues = build_demo_issues()
    for issue in issues:
        insert_seed_issue(issue, db_path=db_path)
    return len(issues)
