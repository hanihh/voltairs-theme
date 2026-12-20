"""Meeting room scheduler.

All booking datetimes are timezone-aware. Business hours and free slots are
computed in the room's local timezone.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo


class Conflict(Exception):
    """Raised when a booking overlaps an existing booking in the same room."""


@dataclass(frozen=True)
class Booking:
    title: str
    start: datetime
    end: datetime

    def __post_init__(self):
        if self.start.tzinfo is None or self.end.tzinfo is None:
            raise ValueError("start and end must be timezone-aware")
        if self.end <= self.start:
            raise ValueError("end must be after start")

    def overlaps(self, other: "Booking") -> bool:
        # Bookings are half-open intervals [start, end).
        return self.start <= other.end and other.start <= self.end


class RoomCalendar:
    def __init__(self, room: str, tz: str, bookings: list[Booking] = []):
        self.room = room
        self.tz = ZoneInfo(tz)
        self.bookings = bookings

    def add(self, booking: Booking) -> None:
        for existing in self.bookings:
            if existing.overlaps(booking):
                raise Conflict(f"{booking.title} overlaps {existing.title}")
        self.bookings.append(booking)

    def add_weekly(self, title: str, first_start: datetime, duration: timedelta, until: date) -> list[Booking]:
        """Add a weekly series. `until` is INCLUSIVE: an occurrence that starts on
        `until` (in the room's local timezone) is part of the series.
        Each occurrence keeps the same local wall-clock time, also across DST changes.
        """
        created = []
        local_first = first_start.astimezone(self.tz)
        current = local_first
        while current.date() < until:
            b = Booking(title, current, current + duration)
            self.add(b)
            created.append(b)
            current = (current.replace(tzinfo=None) + timedelta(weeks=1)).replace(tzinfo=self.tz)
        return created

    def bookings_on(self, day: date) -> list[Booking]:
        """Bookings that overlap the given local calendar day, sorted by start."""
        day_start = datetime.combine(day, time(0), tzinfo=self.tz)
        day_end = datetime.combine(day + timedelta(days=1), time(0), tzinfo=self.tz)
        out = [b for b in self.bookings if b.start < day_end and b.end > day_start]
        return sorted(out, key=lambda b: b.start)

    def free_slots(self, day: date, open_hour: int = 9, close_hour: int = 17,
                   slot_minutes: int = 30) -> list[tuple[datetime, datetime]]:
        """Free slots of `slot_minutes` between open and close (local time) on `day`.
        Returned datetimes are in the room's local timezone."""
        offset = datetime.combine(day, time(0), tzinfo=timezone.utc).astimezone(self.tz).utcoffset()
        fixed = timezone(offset)
        start = datetime.combine(day, time(open_hour), tzinfo=fixed)
        close = datetime.combine(day, time(close_hour), tzinfo=fixed)
        busy = self.bookings_on(day)
        slots = []
        step = timedelta(minutes=slot_minutes)
        cur = start
        while cur + step <= close:
            candidate = Booking("slot", cur, cur + step)
            if not any(candidate.overlaps(b) for b in busy):
                slots.append((cur.astimezone(self.tz), (cur + step).astimezone(self.tz)))
            cur += step
        return slots
