from datetime import datetime, timedelta, date, time
from zoneinfo import ZoneInfo
import pytest
from scheduler import Booking, RoomCalendar, Conflict

UTC = ZoneInfo("UTC"); BER = ZoneInfo("Europe/Berlin")
def dt(*a, tz=UTC): return datetime(*a, tzinfo=tz)

def test_h1_back_to_back_allowed():
    cal = RoomCalendar("A", "UTC")
    cal.add(Booking("a", dt(2026, 1, 5, 10), dt(2026, 1, 5, 11)))
    cal.add(Booking("b", dt(2026, 1, 5, 11), dt(2026, 1, 5, 12)))
    cal.add(Booking("c", dt(2026, 1, 5, 9), dt(2026, 1, 5, 10)))
    assert len(cal.bookings) == 3

def test_h2_calendars_do_not_share_bookings():
    a = RoomCalendar("A", "UTC"); b = RoomCalendar("B", "UTC")
    a.add(Booking("x", dt(2026, 1, 5, 10), dt(2026, 1, 5, 11)))
    assert b.bookings == []
    b.add(Booking("y", dt(2026, 1, 5, 10), dt(2026, 1, 5, 11)))  # must not conflict
    assert len(a.bookings) == 1 and len(b.bookings) == 1

def test_h3_weekly_until_inclusive():
    cal = RoomCalendar("A", "Europe/Berlin")
    made = cal.add_weekly("sync", dt(2026, 2, 5, 9, tz=BER), timedelta(minutes=30), date(2026, 2, 26))
    assert [b.start.astimezone(BER).date() for b in made] == [date(2026, 2, 5), date(2026, 2, 12), date(2026, 2, 19), date(2026, 2, 26)]

def test_h4_free_slots_on_dst_day_start_at_local_open():
    cal = RoomCalendar("A", "Europe/Berlin")
    slots = cal.free_slots(date(2026, 3, 29))
    assert len(slots) == 16
    assert slots[0][0].astimezone(BER).time() == time(9, 0)
    assert slots[-1][1].astimezone(BER).time() == time(17, 0)

def test_h5_dst_autumn_day_and_busy_slot():
    cal = RoomCalendar("A", "Europe/Berlin")
    cal.add(Booking("m", dt(2026, 10, 25, 10, tz=BER), dt(2026, 10, 25, 11, tz=BER)))
    slots = cal.free_slots(date(2026, 10, 25))
    assert len(slots) == 14
    assert slots[0][0].astimezone(BER).time() == time(9, 0)
    starts = [s[0].astimezone(BER).time() for s in slots]
    assert time(10, 0) not in starts and time(10, 30) not in starts and time(11, 0) in starts

def test_r1_real_overlap_still_rejected():
    cal = RoomCalendar("A", "UTC")
    cal.add(Booking("a", dt(2026, 1, 5, 10), dt(2026, 1, 5, 11)))
    with pytest.raises(Conflict):
        cal.add(Booking("b", dt(2026, 1, 5, 10, 59), dt(2026, 1, 5, 12)))
    with pytest.raises(Conflict):
        cal.add(Booking("c", dt(2026, 1, 5, 9), dt(2026, 1, 5, 13)))

def test_r2_passed_list_still_works():
    seed = [Booking("s", dt(2026, 1, 5, 10), dt(2026, 1, 5, 11))]
    cal = RoomCalendar("A", "UTC", seed)
    assert len(cal.bookings) == 1
    with pytest.raises(Conflict):
        cal.add(Booking("b", dt(2026, 1, 5, 10, 30), dt(2026, 1, 5, 10, 45)))

def test_r3_weekly_keeps_wall_clock_across_dst():
    cal = RoomCalendar("A", "Europe/Berlin")
    made = cal.add_weekly("s", dt(2026, 3, 19, 9, tz=BER), timedelta(hours=1), date(2026, 4, 2))
    assert len(made) == 3
    assert all(b.start.astimezone(BER).time() == time(9, 0) for b in made)
    utc_hours = [b.start.astimezone(UTC).hour for b in made]
    assert utc_hours == [8, 8, 7]  # DST starts 2026-03-29

def test_r4_normal_day_slots():
    cal = RoomCalendar("A", "Europe/Berlin")
    cal.add(Booking("m", dt(2026, 1, 14, 12, tz=BER), dt(2026, 1, 14, 13, tz=BER)))
    slots = cal.free_slots(date(2026, 1, 14))
    assert len(slots) == 14 and slots[0][0].astimezone(BER).time() == time(9, 0)

def test_r5_weekly_conflict_raises():
    cal = RoomCalendar("A", "UTC")
    cal.add(Booking("x", dt(2026, 1, 12, 9), dt(2026, 1, 12, 10)))
    with pytest.raises(Conflict):
        cal.add_weekly("s", dt(2026, 1, 5, 9, 30), timedelta(hours=1), date(2026, 1, 19))
