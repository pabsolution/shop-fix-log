"""SQLite storage for Shop Fix Log."""

from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from app.constants import CATEGORIES, PRIORITIES, STATUSES
from app.timeutil import format_duration, minutes_between, parse_iso, to_iso, utc_now
from app.workflow import WorkflowError, validate_transition

DEFAULT_DB_PATH = Path(os.environ.get("SHOP_FIX_LOG_DB", "data/shop_fix_log.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS issues (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    category TEXT NOT NULL CHECK (category IN ('card_machine', 'printer', 'wifi', 'till', 'other')),
    priority TEXT NOT NULL CHECK (priority IN ('low', 'medium', 'high')),
    reporter_name TEXT NOT NULL,
    description TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('open', 'in_progress', 'resolved')),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    resolved_at TEXT,
    resolution_notes TEXT,
    reopen_note TEXT
);

CREATE TABLE IF NOT EXISTS issue_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    issue_id INTEGER NOT NULL,
    from_status TEXT,
    to_status TEXT NOT NULL,
    note TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (issue_id) REFERENCES issues(id)
);
"""


def resolve_db_path(db_path: str | Path | None = None) -> Path:
    path = Path(db_path) if db_path else Path(os.environ.get("SHOP_FIX_LOG_DB", DEFAULT_DB_PATH))
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


@contextmanager
def connect(db_path: str | Path | None = None) -> Iterator[sqlite3.Connection]:
    path = resolve_db_path(db_path)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: str | Path | None = None) -> Path:
    path = resolve_db_path(db_path)
    with connect(path) as conn:
        conn.executescript(SCHEMA)
    return path


def _row_to_issue(row: sqlite3.Row) -> dict[str, Any]:
    issue = dict(row)
    created = parse_iso(issue["created_at"])
    resolved = parse_iso(issue.get("resolved_at"))
    minutes = None
    if issue["status"] == "resolved" and created and resolved:
        minutes = minutes_between(created, resolved)
    issue["time_to_close_minutes"] = minutes
    issue["time_to_close_display"] = format_duration(minutes)
    return issue


def create_issue(payload: dict[str, str], db_path: str | Path | None = None) -> dict[str, Any]:
    now = to_iso(utc_now())
    with connect(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO issues (
                title, category, priority, reporter_name, description,
                status, created_at, updated_at, resolved_at, resolution_notes, reopen_note
            ) VALUES (?, ?, ?, ?, ?, 'open', ?, ?, NULL, NULL, NULL)
            """,
            (
                payload["title"],
                payload["category"],
                payload["priority"],
                payload["reporter_name"],
                payload["description"],
                now,
                now,
            ),
        )
        issue_id = cursor.lastrowid
        conn.execute(
            """
            INSERT INTO issue_events (issue_id, from_status, to_status, note, created_at)
            VALUES (?, NULL, 'open', ?, ?)
            """,
            (issue_id, "Fault reported", now),
        )
        row = conn.execute("SELECT * FROM issues WHERE id = ?", (issue_id,)).fetchone()
    return _row_to_issue(row)


def get_issue(issue_id: int, db_path: str | Path | None = None) -> dict[str, Any] | None:
    with connect(db_path) as conn:
        row = conn.execute("SELECT * FROM issues WHERE id = ?", (issue_id,)).fetchone()
        if row is None:
            return None
        issue = _row_to_issue(row)
        events = conn.execute(
            """
            SELECT id, issue_id, from_status, to_status, note, created_at
            FROM issue_events
            WHERE issue_id = ?
            ORDER BY id ASC
            """,
            (issue_id,),
        ).fetchall()
        issue["events"] = [dict(event) for event in events]
        return issue


def list_issues(
    *,
    status: str | None = None,
    category: str | None = None,
    db_path: str | Path | None = None,
) -> list[dict[str, Any]]:
    clauses: list[str] = []
    params: list[Any] = []
    if status:
        if status not in STATUSES:
            raise ValueError(f"Unknown status filter '{status}'.")
        clauses.append("status = ?")
        params.append(status)
    if category:
        if category not in CATEGORIES:
            raise ValueError(f"Unknown category filter '{category}'.")
        clauses.append("category = ?")
        params.append(category)

    sql = "SELECT * FROM issues"
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    sql += """
        ORDER BY
            CASE status
                WHEN 'open' THEN 0
                WHEN 'in_progress' THEN 1
                ELSE 2
            END,
            CASE priority
                WHEN 'high' THEN 0
                WHEN 'medium' THEN 1
                ELSE 2
            END,
            created_at DESC
    """
    with connect(db_path) as conn:
        rows = conn.execute(sql, params).fetchall()
    return [_row_to_issue(row) for row in rows]


def change_status(
    issue_id: int,
    new_status: str,
    *,
    resolution_notes: str | None = None,
    reopen_note: str | None = None,
    db_path: str | Path | None = None,
) -> dict[str, Any]:
    with connect(db_path) as conn:
        row = conn.execute("SELECT * FROM issues WHERE id = ?", (issue_id,)).fetchone()
        if row is None:
            raise KeyError(issue_id)

        current = dict(row)
        notes = validate_transition(
            current["status"],
            new_status,
            resolution_notes=resolution_notes,
            reopen_note=reopen_note,
        )

        now = to_iso(utc_now())
        resolved_at = current["resolved_at"]
        stored_resolution = current["resolution_notes"]
        stored_reopen = current["reopen_note"]
        event_note = None

        if new_status == "in_progress":
            event_note = "Work started"
        elif new_status == "resolved":
            resolved_at = now
            stored_resolution = notes["resolution_notes"]
            event_note = stored_resolution
        elif new_status == "open" and current["status"] == "resolved":
            resolved_at = None
            stored_reopen = notes["reopen_note"]
            event_note = stored_reopen

        conn.execute(
            """
            UPDATE issues
            SET status = ?, updated_at = ?, resolved_at = ?,
                resolution_notes = ?, reopen_note = ?
            WHERE id = ?
            """,
            (new_status, now, resolved_at, stored_resolution, stored_reopen, issue_id),
        )
        conn.execute(
            """
            INSERT INTO issue_events (issue_id, from_status, to_status, note, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (issue_id, current["status"], new_status, event_note, now),
        )

    issue = get_issue(issue_id, db_path=db_path)
    assert issue is not None
    return issue


def summary_metrics(db_path: str | Path | None = None) -> dict[str, Any]:
    issues = list_issues(db_path=db_path)
    counts = {status: 0 for status in STATUSES}
    by_category = {category: 0 for category in CATEGORIES}
    by_priority = {priority: 0 for priority in PRIORITIES}
    resolved_minutes: list[float] = []

    for issue in issues:
        counts[issue["status"]] += 1
        by_category[issue["category"]] += 1
        by_priority[issue["priority"]] += 1
        if issue["status"] == "resolved" and issue["time_to_close_minutes"] is not None:
            resolved_minutes.append(issue["time_to_close_minutes"])

    average = None
    if resolved_minutes:
        average = round(sum(resolved_minutes) / len(resolved_minutes), 1)

    return {
        "total": len(issues),
        "open": counts["open"],
        "in_progress": counts["in_progress"],
        "resolved": counts["resolved"],
        "by_category": by_category,
        "by_priority": by_priority,
        "average_resolution_minutes": average,
        "average_resolution_display": format_duration(average),
        "resolved_with_times": len(resolved_minutes),
    }


def issue_count(db_path: str | Path | None = None) -> int:
    with connect(db_path) as conn:
        row = conn.execute("SELECT COUNT(*) AS n FROM issues").fetchone()
    return int(row["n"])


def insert_seed_issue(issue: dict[str, Any], db_path: str | Path | None = None) -> None:
    """Insert a fully specified demo issue, including timestamps and events."""
    with connect(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO issues (
                title, category, priority, reporter_name, description,
                status, created_at, updated_at, resolved_at, resolution_notes, reopen_note
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                issue["title"],
                issue["category"],
                issue["priority"],
                issue["reporter_name"],
                issue["description"],
                issue["status"],
                issue["created_at"],
                issue["updated_at"],
                issue.get("resolved_at"),
                issue.get("resolution_notes"),
                issue.get("reopen_note"),
            ),
        )
        issue_id = cursor.lastrowid
        for event in issue.get("events", []):
            conn.execute(
                """
                INSERT INTO issue_events (issue_id, from_status, to_status, note, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    issue_id,
                    event.get("from_status"),
                    event["to_status"],
                    event.get("note"),
                    event["created_at"],
                ),
            )


# Re-export for callers that catch workflow failures from change_status.
__all__ = [
    "WorkflowError",
    "change_status",
    "create_issue",
    "get_issue",
    "init_db",
    "insert_seed_issue",
    "issue_count",
    "list_issues",
    "summary_metrics",
]
