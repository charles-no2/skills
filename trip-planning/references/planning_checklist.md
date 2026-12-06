# Planning checklist

Run this checklist for every trip, in SKILL.md step 4c. It applies to any traveller. The traveller's own tastes are a separate input, from step 1.

Mark every item **PASS**, **FIXED** (you changed the plan) or **N/A**, and give a one-line reason. Show the result in the output (step 5). An item you have not checked is not a pass.

Each item names the real miss that it prevents.

---

## A. Frame: before you discover or build

- [ ] **A1. Pace is two separate dials.** Settle both before you build. Do not let one stand in for the other.
  - **Energy** (set for each trip): how much walking and climbing, how early the starts, how much rest. "Relaxed" usually means this dial. Ask about it for each trip, and do not carry it over from an earlier trip.
  - **Dwell style** (a personal habit, and usually the same from trip to trip): many short looks and side quests, or a few long, deep visits. Read it from the saved preferences. Ask only if it is not saved.

  A relaxed trip can still have many short stops. Low energy means less walking and more rest. It does not mean longer time at each stop.
  Real miss: Bristol. "A relaxing trip" was read as long stays at fewer stops. The traveller kept the energy low but explored in short bursts: the Old City took 23 min vs 45 planned, the bakery 17 vs 45, and about 45 min went on unplanned wandering.
- [ ] **A2. The hard deadline and its backup.** Name the one fixed time, such as the return train, a flight or a check-in cut-off. Find the next departure after it as a backup.
  Real miss: Bristol, Dec 2026. The day-2 start slipped 50 min and the traveller caught the backup 14:31 train, not the 14:00.
- [ ] **A3. Where the base is.** Find the hotel's distance from the arrival station and from the evening plans. If the hotel is on the way (a detour of 10 min or less), drop the bags first. Carrying a bag all day costs more than the stop.
  Real miss: Bristol. The plan removed the bag drop and the traveller did it anyway. It took about 25 min.
- [ ] **A4. Meal windows.** Find every meal window the trip spans (07–09, 12–14, 18–20) and give each one a stop.
- [ ] **A5. Trip style.** Search how people usually do this trip, and what the destination offers that the origin does not (SKILL.md step 1b). If more than one style is reasonable, settle it with the traveller (step 1c) before you discover stops. Do not choose stops from generic "top things to do" lists alone.
  Real miss: Bristol. The plan included Bristol Museum & Art Gallery. Local advice said to skip it, because London's museums are better, and the traveller did.

## B. Day shape: after build, for each day

- [ ] **B1. Walking load.** Add up each day's walking time and distance, and note the climbs. Treat about 10 km, or two or more steep climbs, as a full day for a relaxed trip. This is a starting point; adjust it with feedback. Flag any day over it and cut or swap in transit.
  Real miss: Bristol, Saturday. The traveller was 40 min ahead of the clock, but their feet ran out and the dinner was dropped.
- [ ] **B2. Evenings after a full day.** Put the evening near the base: 10 min or less by foot or transit. If it is further, mark it optional. Never put a far, booked, non-refundable dinner after a long walking day.
- [ ] **B3. Mid-afternoon rest.** On a full walking day with a central base, plan 45–60 min at the base around 15:30–17:00.
  Real miss: Bristol. A 30-min check-in became a 63-min rest, and that rest made the evening possible.
- [ ] **B4. Day-2 start.** After a long day 1, start day 2 at about 09:30 at the earliest. Plan the checkout and the bag around that time.
  Real miss: Bristol. The planned 08:35 start was "way too early".
- [ ] **B5. Set each stop's length from the dwell style and the size of the place. Leave slack in the day, not in each stop.** Use the table "Dwell by place size and dwell style" in `references/value_formula.md`. The size of the place matters more than its type: a small arcade is a quick look, and a large site keeps even a short-stop traveller for hours. Then leave at least one 30–60 min unplanned block in each half-day. Padded stops go unused, while rest and detours get no time.
  Real miss: Bristol. Clifton Arcade took 3 min ("would spend more time here if larger"), but the SS Great Britain and its museum took about 1 h 40 min.
- [ ] **B6. Walks past landmarks.** Choose walking routes that pass free sights, such as churches, squares and docks. These get seen at no cost.
- [ ] **B7. Leg padding.** Driving legs use `--drive-pad-pct` (default 25%). For a relaxed walking trip, pad walks by about 35%. Use more for hills.
- [ ] **B8. Give each unplanned block a side-quest menu.** For each free block, list optional places within about 10 min walk of the route: a church, a market, a shop, a dock, a lane. Give each one its walking time and why it is worth a look. Do not schedule them. The traveller picks on the day. Size the list from the dwell style: 3–4 for each half-day for a short-stop explorer, 1–2 or none for a deep visitor.
  Real miss: Bristol. Some of the best moments were unplanned detours: the dry dock, the M Shed shop and about 45 min of wandering. The plan only listed M Shed under "left out", so the traveller found the rest by chance.

## C. Per stop: reality check (step 4b in detail)

- [ ] **C1. Open on the date.** Web-search the operator's page for seasonal openings and temporary closures. Never assume a stop is open.
  Real miss: Giant Cedars Boardwalk was closed all season.
- [ ] **C2. Real seasonal hours.** Google Places often shows summer hours for seasonal venues. Check the winter hours for every stop with a hard closing time.
  Real miss: Cabot Tower and Clifton Observatory.
- [ ] **C3. Arrival time plus stay must end before closing.** The build checks hours only at arrival. Check by hand that arrival plus dwell time is before closing.
  Real miss: the first Bristol build put the museum past its 17:00 close.
- [ ] **C4. Hard-closing venues go early.** Put them early in the day. Check them against a realistic late arrival, not the planned one.
  Real miss: the traveller reached Cave & Basin with less than 30 min to spare.
- [ ] **C5. Viewpoints need a plan B and a check on the day.** Pair every viewpoint or tower with a nearby fallback. List it under "check on the day". In winter, time viewpoints for sunset.
  Real miss: Bristol. Both lookouts were closed on the day, one for a roof leak. Neither closure appeared in any data.
- [ ] **C6. Hazards tied to the stop.** Match each road event or transport engineering work to the specific leg and arrival time. Add the delay to the travel time.
  Real misses: Rogers Pass on the Revelstoke trip, and GWR (Great Western Railway) engineering work at Paddington.
- [ ] **C7. Meal setting.** Check the setting in photos and reviews, as well as the menu and price. Match the traveller's example on atmosphere and food quality, not on keywords. Check for queues and booking needs.
  Real misses: Bacchus Café was a keyword match. Cargo Cantina's food was casual, but the room felt like a pub or a fine-dining restaurant.
- [ ] **C8. Tickets and booking.** Find the timed tickets, passes, fees and booking requirements for each stop.

## D. Output

- [ ] **D1. Show the checklist.** Show a compact result: list only the FIXED and flagged items, plus "all other items pass".
- [ ] **D2. "Check on the day" list.** List the viewpoint closures, the weather, the transport engineering works, and the backup train or route.
- [ ] **D3. Prep list.** Build the "Before you go" to-do list from the plan, in these groups:
  - **Book or buy ahead:** timed-entry tickets, tables, trains, passes.
  - **Download:** a Google Maps offline area that covers every stop, the leaflet, and the transport app.
  - **Confirm:** service and event times, and engineering works.
  - **Pack:** clothes for the forecast and the terrain, and the payment method for local transport.
  - **Check on the day:** the items from D2.

  Give each item a due label such as "this week", "day before" or "morning".
- [ ] **D4. Pins for every stop and station.** Every leg that is not a short walk names the stop or station where the traveller gets on, gets off or changes, and each one gets a Google Maps link.
  Real miss: the Bristol leaflet named "Triangle West" and "Clifton Village" bus stops with no map link, so the traveller could not find where to wait.
