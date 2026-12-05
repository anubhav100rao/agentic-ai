"""The only place shopcore reads the wall clock.

Everything else calls clock.now(), so tests can freeze and advance time.
"""
from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone

from shopcore.errors import ValidationError

_frozen_at: datetime | None = None


def now() -> datetime:
    """Current time, always timezone-aware UTC."""
    if _frozen_at is not None:
        return _frozen_at
    return datetime.now(timezone.utc)


@contextmanager
def frozen(at: datetime) -> Iterator[None]:
    global _frozen_at
    if at.tzinfo is None:
        raise ValidationError("frozen() needs a timezone-aware datetime")
    previous = _frozen_at
    _frozen_at = at
    try:
        yield
    finally:
        _frozen_at = previous


def advance(delta: timedelta) -> datetime:
    """Move a frozen clock forward. Only valid inside frozen()."""
    global _frozen_at
    if _frozen_at is None:
        raise ValidationError("advance() only works while the clock is frozen")
    _frozen_at = _frozen_at + delta
    return _frozen_at
