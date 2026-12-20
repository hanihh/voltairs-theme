# Bug report: scheduler misbehaves (4 reports from users)

1. "I booked 10:00-11:00 and then 11:00-12:00 in the same room. The second booking was rejected as a conflict." (A test for this already exists and fails.)
2. "I created two calendars (room A and room B) in the same process without passing a bookings list. Bookings I made in room A also show up in room B."
3. "Our room is in Europe/Berlin. I made a weekly series every Thursday 09:00 with `until=2026-02-26` (a Thursday). The meeting on 26 February is missing."
4. "Room in Europe/Berlin. On 2026-03-29 (the day clocks change to summer time) the free slots run from 10:00 to 18:00 local time instead of 09:00 to 17:00. Other days look fine."

Fix all four bugs in `scheduler.py`. Do not change the public API. Add tests for each fix.
