from datetime import datetime, timedelta, date
from zoneinfo import ZoneInfo
import pytest
from scheduler import Booking, RoomCalendar, Conflict

UTC = ZoneInfo("UTC")

def dt(*a, tz=UTC):
    return datetime(*a, tzinfo=tz)

def test_real_overlap_is_rejected():
    cal = RoomCalendar("A", "UTC", [])
    cal.add(Booking("a", dt(2026, 1, 5, 10), dt(2026, 1, 5, 11)))
    with pytest.raises(Conflict):
        cal.add(Booking("b", dt(2026, 1, 5, 10, 30), dt(2026, 1, 5, 11, 30)))

def test_back_to_back_bookings_are_allowed():
    cal = RoomCalendar("A", "UTC", [])
    cal.add(Booking("a", dt(2026, 1, 5, 10), dt(2026, 1, 5, 11)))
    cal.add(Booking("b", dt(2026, 1, 5, 11), dt(2026, 1, 5, 12)))
    assert len(cal.bookings) == 2
