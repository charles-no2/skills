# Trip check checklist

Run this checklist in steps 1 and 2 of this skill, for every trip. The items apply to every traveller. The traveller's own preferences are a separate input.

Mark each item for each day or each stop that it applies to. Give a reason of one line. The marks are in step 4 of this skill. An item that you did not check is never a PASS.

Each item names the real planning mistake that it prevents.

---

## Each stop: the real-world check

- [ ] **C1. Open on the date.** Search the operator's page for seasonal opening dates and temporary closures. Never assume that a stop is open.
  Real mistake: Giant Cedars Boardwalk was closed for the whole season.
- [ ] **C2. Real seasonal hours.** Google Places often shows summer hours for seasonal places. Check the winter hours for each stop with a hard closing time.
  Real mistakes: Cabot Tower and Clifton Observatory.
- [ ] **C3. Arrival plus dwell is before closing.** A route planner often checks the hours at arrival only. Check that the arrival time plus `dwell_min` is before the closing time.
  Real mistake: the first Bristol build put the museum visit after the museum closed at 17:00.
- [ ] **C4. Stops with a hard closing time go early.** Put them early in the day. Check them against a late arrival, not against the planned arrival.
  Real mistake: the traveller arrived at Cave & Basin less than 30 min before it closed.
- [ ] **C5. Each viewpoint has a plan B and a check on the day.** Give each viewpoint or tower a nearby replacement. Add the viewpoint to "Check on the day". In winter, put viewpoints at sunset.
  Real mistake: Bristol. Both viewpoints were closed on the day. One was closed for a roof leak. No data showed either closure.
- [ ] **C6. Each hazard belongs to a leg.** Match each road event or each transport engineering work to its leg and its arrival time. Add the delay to the leg time.
  Real mistakes: Rogers Pass on the Revelstoke trip, and the engineering work of GWR (Great Western Railway) at Paddington.
- [ ] **C7. Tickets and bookings.** For each stop, find the timed tickets, passes, fees and the need to book.

## Shape of the day: for each day

- [ ] **C8. Walking load.** Add the walking time and the walking distance of each day. Note the climbs. For a relaxed trip, about 10 km or two or more steep climbs make a full day. This number is a starting point. Change it from feedback. When a day is over this load, remove a stop, or replace a walk with transit.
  Real mistake: Bristol, Saturday. The traveller was 40 min ahead of the clock, but the traveller's feet were tired and the traveller did not go to dinner.
- [ ] **C9. Evenings after a full day.** Put the evening near the base: 10 min or less on foot or by transit. When the evening is farther away, mark it as optional. Never put a far, booked dinner that has no refund after a long walking day.
- [ ] **C10. Rest in the middle of the afternoon.** On a full walking day with a central base, plan 45–60 min at the base at about 15:30–17:00.
  Real mistake: Bristol. A check-in of 30 min became a rest of 63 min. That rest made the evening possible.
- [ ] **C11. The start of day 2.** After a long day 1, start day 2 at 09:30 or later. Plan the checkout and the bags around that time.
  Real mistake: Bristol. The traveller said that the planned start at 08:35 was "way too early".
- [ ] **C12. Time at each stop comes from the dwell style and the size of the place. Spare time goes into the day, not into each stop.** Use this table. Include the walk in, toilets and queues. The size of the place is more important than its type.

  | Place size | Examples | Short-stop explorer | Deep visitor |
  |---|---|---|---|
  | Glance | photo spot, small arcade, church pop-in, shopfront | 5–15 min | 15–30 min |
  | Small | bakery or café stop, old-town lanes, small garden | 15–25 min | 30–45 min |
  | Medium | viewpoint or tower with a climb, market, short trail | 25–40 min | 45–75 min |
  | Large, immersive | museum ship, major museum, castle, big park | 90–120 min | 2–4 h |

  A small arcade is a short look. A large site keeps even a short-stop traveller for hours. Then make sure that each half-day has one or more unplanned blocks of 30–60 min. Extra time in a stop stays unused, and rest and detours get no time.
  Real mistake: Bristol. Clifton Arcade took 3 min ("would spend more time here if larger"). The SS Great Britain and its museum took about 1 h 40 min.
- [ ] **C13. Walks past landmarks.** Choose walking routes that go past free sights, for example churches, squares and docks. The traveller sees them at no cost.
- [ ] **C14. Pad on each leg.** Driving legs use a pad of 0.25. For a relaxed walking trip, the pad on walks is about 0.35. Use more for hills.
- [ ] **C15. A side-quest list for each unplanned block.** For each unplanned block, list optional places within about 10 min walk of the route: a church, a market, a shop, a dock, a lane. Give each place its walking time and the reason it is worth a look. Do not put them in the schedule. The traveller chooses on the day. The dwell style gives the length of the list: 3–4 places for each half-day for a short-stop traveller, and 0–2 for a deep traveller.
  Real mistake: Bristol. Some of the best moments were unplanned detours: the dry dock, the M Shed shop and about 45 min of walking with no plan. The plan listed M Shed only under "left out". The traveller found the other places by chance.

- [ ] **C16. Times on 5-minute marks.** Each arrival, departure and time at a stop in the plan is on a 5-minute mark, for example 13:45. Only fixed times keep their real minute: a train or bus departure, a booked slot, a service. The arrival at a fixed time is on a mark before it, with time to board or check in. When a time is off a mark, write a `dwell` change line with a multiple of 5, or a `window` change line on a mark.
  Mistake it prevents: a time such as 13:42 reads as a promise to the minute. A timetable that exact is usually too tight to keep on foot.
