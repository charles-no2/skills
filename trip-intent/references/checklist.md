# Trip intent checklist

Run this checklist in step 6 of the trip-intent skill, for every trip. The items apply to every traveller. The traveller's own preferences are a separate input.

Mark each item with one of these marks, and give a reason of one line:
- **PASS:** you checked the item and it holds.
- **N/A:** the item does not apply to this trip.
- **UNCHECKED:** you could not check the item. An item that you did not check is never a PASS.

Each item names the real planning mistake that it prevents.

The item ids continue the ids of the old single checklist. Other skills use the same ids: A4 is in trip-meals, B and C are in `trip-check`, and D is in trip-planning.

---

- [ ] **A1. Pace is two separate settings.** Settle both settings before any build. Do not let one setting replace the other.
  - **Energy** (set for each trip): how much walking and climbing, how early the starts, and how much rest. "Relaxed" usually means this setting. Ask about energy for each trip. Do not use the value from an earlier trip.
  - **Dwell style** (a personal habit that usually stays the same from trip to trip): many short looks and side quests, or a few long visits. Read it from the saved preferences. Ask only when the saved preferences hold no dwell style.

  A relaxed trip can still have many short stops. Low energy means less walking and more rest. Low energy does not mean more time at each stop.
  Real mistake: Bristol. The planner read "a relaxing trip" as long stays at fewer stops. The traveller kept the energy low but explored in short bursts. The Old City took 23 min against 45 min planned. The bakery took 17 min against 45 min planned. About 45 min went on unplanned walks.
- [ ] **A2. The deadline and its backup.** Name the one fixed time at the end of the trip, for example the return train, a flight or a check-in cut-off. Find the next departure after it, and record it as the backup.
  Real mistake: Bristol, December 2026. The start of day 2 slipped by 50 min. The traveller caught the backup train at 14:31, not the train at 14:00.
- [ ] **A3. The base.** Find the distance from the arrival station to the hotel, and from the hotel to the evening plans. If the hotel adds 10 min or less to the route, the traveller leaves the bags there first. A bag that the traveller carries all day costs more time than the stop.
  Real mistake: Bristol. The plan removed the stop to leave the bags. The traveller made the stop all the same. It took about 25 min.
- [ ] **A5. Trip style.** Search how people usually do this trip, and what the destination has that the origin does not have (trip-intent step 3). If more than one style is reasonable, settle the style with the traveller (trip-intent step 4) before any search for stops. Do not choose stops only from general "top things to do" lists.
  Real mistake: Bristol. The plan included Bristol Museum & Art Gallery. Local advice said to skip it, because London's museums are better. The traveller skipped it.
