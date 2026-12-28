"""Timestamp helpers and time-to-close formatting."""

from __future__ import annotations

from datetime import datetime, timezone


def utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


def to_iso(value: datetime | None) -> str | None:
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).replace(microsecond=0).isoformat()


def parse_iso(value: str | None) -> datetime | None:
    if not value:
        return None
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def minutes_between(start: datetime, end: datetime) -> float:
    seconds = (end - start).total_seconds()
    return round(max(seconds, 0) / 60.0, 1)


def format_duration(minutes: float | None) -> str | None:
    if minutes is None:
        return None
    total_minutes = int(round(minutes))
    if total_minutes < 1:
        return "under 1 minute"
    hours, mins = divmod(total_minutes, 60)
    parts: list[str] = []
    if hours == 1:
        parts.append("1 hour")
    elif hours > 1:
        parts.append(f"{hours} hours")
    if mins == 1:
        parts.append("1 minute")
    elif mins > 1 or not parts:
        parts.append(f"{mins} minutes")
    return " ".join(parts)


def format_timestamp(value: str | None) -> str:
    parsed = parse_iso(value)
    if parsed is None:
        return "—"
    return parsed.strftime("%d %b %Y, %H:%M UTC")
