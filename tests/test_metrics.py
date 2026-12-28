from datetime import datetime, timedelta, timezone

from app.database import insert_seed_issue, summary_metrics
from app.timeutil import format_duration, minutes_between, to_iso
from tests.conftest import sample_issue


def test_minutes_between_and_duration_format():
    start = datetime(2026, 3, 18, 10, 0, tzinfo=timezone.utc)
    end = start + timedelta(hours=2, minutes=15)
    minutes = minutes_between(start, end)
    assert minutes == 135.0
    assert format_duration(minutes) == "2 hours 15 minutes"
    assert format_duration(1) == "1 minute"
    assert format_duration(60) == "1 hour"
    assert format_duration(0.2) == "under 1 minute"


def test_resolved_issue_records_time_to_close(client):
    created = client.post("/api/issues", json=sample_issue()).json()
    issue_id = created["id"]
    client.post(f"/api/issues/{issue_id}/status", json={"status": "in_progress"})
    resolved = client.post(
        f"/api/issues/{issue_id}/status",
        json={"status": "resolved", "resolution_notes": "Power-cycled the printer and printed a test slip."},
    ).json()

    assert resolved["time_to_close_minutes"] >= 0
    assert resolved["time_to_close_display"]
    assert resolved["resolved_at"] >= resolved["created_at"]


def test_open_issue_has_no_time_to_close(client):
    issue = client.post("/api/issues", json=sample_issue()).json()
    assert issue["time_to_close_minutes"] is None
    assert issue["time_to_close_display"] is None


def test_average_resolution_time_uses_resolved_issues_only(db_path, client):
    start = datetime(2026, 3, 18, 9, 0, tzinfo=timezone.utc)

    insert_seed_issue(
        {
            "title": "Resolved in one hour",
            "category": "wifi",
            "priority": "medium",
            "reporter_name": "Priya Shah",
            "description": "Guest Wi-Fi dropped at the window seats for about an hour.",
            "status": "resolved",
            "created_at": to_iso(start),
            "updated_at": to_iso(start + timedelta(hours=1)),
            "resolved_at": to_iso(start + timedelta(hours=1)),
            "resolution_notes": "Restarted the router and confirmed guest devices reconnect.",
            "reopen_note": None,
            "events": [],
        },
        db_path=db_path,
    )
    insert_seed_issue(
        {
            "title": "Resolved in three hours",
            "category": "printer",
            "priority": "high",
            "reporter_name": "Owen Blake",
            "description": "Kitchen printer skipped tickets until the cable was reseated.",
            "status": "resolved",
            "created_at": to_iso(start),
            "updated_at": to_iso(start + timedelta(hours=3)),
            "resolved_at": to_iso(start + timedelta(hours=3)),
            "resolution_notes": "Reseated the cable and printed three test tickets.",
            "reopen_note": None,
            "events": [],
        },
        db_path=db_path,
    )
    client.post("/api/issues", json=sample_issue())

    summary = client.get("/api/issues").json()["summary"]
    assert summary["resolved"] == 2
    assert summary["open"] == 1
    assert summary["average_resolution_minutes"] == 120.0
    assert summary["average_resolution_display"] == "2 hours"

    direct = summary_metrics(db_path)
    assert direct["average_resolution_minutes"] == 120.0


def test_board_shows_average_resolution_time(seeded_client):
    page = seeded_client.get("/")
    assert page.status_code == 200
    assert "Average time to close" in page.text
    summary = seeded_client.get("/api/issues").json()["summary"]
    assert summary["resolved"] >= 1
    assert summary["average_resolution_minutes"] is not None
    assert summary["average_resolution_display"] in page.text
