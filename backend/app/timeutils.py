from datetime import datetime, timezone

def to_utc_naive(value: datetime) -> datetime:
    """Convert any datetime to UTC without timezone info, for storing in SQLite."""
    if value.tzinfo is None:
        return value
    return value.astimezone(timezone.utc).replace(tzinfo=None)

def utc_now_naive() -> datetime:
    """The current time in UTC, in the same format we store."""
    return datetime.now(timezone.utc).replace(tzinfo=None)