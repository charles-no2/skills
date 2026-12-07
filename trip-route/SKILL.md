---
name: trip-route
description: Build a timed route with stops for a trip in a time window, with Google Maps. Find places along the way or in a city, and rank them. Fit them into the time with real travel times and opening hours. Write one plan file for each day, with Google Maps links. Handles driving, walking, cycling and transit, time zones, travel padding, trips of more than one day, and stops in a fixed order. Use when someone gives an origin, a destination or a city, a start and end time and a travel mode, and wants a timed route. Example: "plan a scenic drive from Vancouver to Banff on Saturday 08:00–20:00". Also use for "trip-route", or to change a route that this skill built ("drop the museum", "start at 10:00"). The trip-planning skill also runs this skill as a stage, and receives a TRIP-ROUTE block. Needs Python 3 and a GOOGLE_MAPS_API_KEY.
compatibility: Python 3 (standard library only), network access, and a GOOGLE_MAPS_API_KEY environment variable.
---

# Trip route

Turn a trip into timed plan files. This skill does not search the web for opening dates or closures. The `trip-check` skill does those checks.

This skill works in two ways:
- **On its own.** A person gives the trip in their own words. Answer them in plain words (see "Answer a person").
- **As a stage of another skill.** A caller skill, for example `trip-planning`, gives a TRIP-INTENT block. Do not ask the traveller questions. Return the TRIP-ROUTE block (see "Return a block").

Terms in this file:
- The **person** is the human who asked for this skill in this session. The person is often the traveller, but not always.
- `<skill-dir>` is the folder that holds this SKILL.md.
- `$WORKDIR` is the working folder for this trip. Write all state files and plan files there. Never write them in the skill folder.
- A **candidate** is a place that `discover` found. A **stop** is a candidate that the plan keeps. A **leg** is the travel between two points.
- `dwell_min` is the time at a stop, in minutes.
- The **pad** is extra travel time that `build` adds to each leg, as a fraction of the leg. For example, 0.25 adds 25%.
- A **5-minute mark** is a clock time whose minutes are a multiple of 5, for example 13:45. 13:42 is not on a mark.
- A **fixed time** is a time that the plan cannot move: a train or bus departure, a booked slot, a service, or the trip start.

## Times on 5-minute marks
Each planned time is on a 5-minute mark. A time such as 13:42 looks exact, and an exact timetable is usually too tight.
- `build` and `_build_timeline` round each arrival and each departure up to the next mark. The extra minutes of an arrival go into the pad of the leg (`drive_min` and `drive_pad_min`). The extra minutes of a departure go into the time at the stop (`dwell_min`). Rounding always goes up, so it only adds slack.
- Set each `dwell_min` to a multiple of 5. Then the rounding does not change the time at the stop.
- Write each time that you give the scripts on a mark: `--start`, `--end`, the start of each segment in step 4, and the times in `window` and `add` change lines. The exception is a fixed time.
- A fixed time keeps its real minute. Example: the backup train departs at 14:31. Plan the arrival at the station on a mark before it, for example 14:20.

## Requirements
- Export `GOOGLE_MAPS_API_KEY`. The setup is in `references/api_setup.md`. Without the key, the scripts stop with a message. Return STATUS BLOCKED with that message. Never make a plan without the key.
- Python 3 standard library only. You do not need to install anything.

## Input
This skill needs the items in this table. Take each item from the TRIP-INTENT block when a caller skill gave one. Otherwise take it from what the person wrote, then from the traveller's saved preferences when your environment keeps information between sessions, then from the default.

| Item | From TRIP-INTENT | Default |
|---|---|---|
| Origin | `Origin` | required |
| Destination, or the city for a city trip | `Destination` | required |
| Start and end date and time | `Start`, `End` | required |
| Travel mode: driving, walking, cycling or transit | `Mode` | required |
| Days: the date, the start and end time, and the start and end place of each day | `Days` | One day for a one-day trip. For more days: the first day starts at the trip start. The last day ends at the trip end. The other days run 09:30–21:00, from the hotel and back to the hotel. |
| Hotel, for an overnight trip | `Base` | none |
| Dwell style: `short-stop` (many short looks) or `deep` (a few long visits) | `Dwell style` | short-stop |
| Queries: what to search for | `Queries` | Write 1–4 queries from what the person asked for, for example `historic harbour Bristol`. When the person named nothing, give none for a drive. For a city trip, use `top sights <city>`. |
| Weights: a JSON map from a keyword to a multiplier | `Weights` | Make one from what the person likes or avoids, or `{}`. |
| Skip: places the traveller must not visit | `Skip` | the places the person said no to, or none |
| Fixed times: trains, bookings, check-ins | `Deadline`, `Base` | the ones the person gave, or none |

When a required item is missing and the person can answer in this session, ask for all missing items in one message. When no one can answer, return STATUS BLOCKED and name the missing items in `Reason`.

When a person wants help to choose the trip style first, use the `trip-intent` skill before this skill. Example: "what is worth doing in Bristol?"

The other inputs:
- **$WORKDIR.** A caller skill gives it. On its own, make a new folder for the trip, for example `./trip-bristol-2026-12-12`, and tell the person where it is.
- **Round:** 1 for the first build. Add 1 for each later build. On its own, use 1 for a new trip, and the next number when the person asks for changes to a route in the same `$WORKDIR`.
- **Changes** (optional): change lines from `trip-meals`, `trip-check` or the traveller. When a person asks for a change in their own words, write it as a change line. Each change line has one of the formats below. The fields use ` | ` between them.

| Change line | What it does |
|---|---|
| `value \| <candidate name> \| <number>` | Sets the value of the candidate. |
| `dwell \| <candidate name> \| <minutes>` | Sets `dwell_min` of the candidate. |
| `drop \| <candidate name> \| <reason>` | Sets the value of the candidate to 0. |
| `add \| <place name and town> \| <day number> \| <dwell minutes> \| <HH:MM target arrival, or any>` | Adds a new candidate (step 2). |
| `order \| <day number> \| <stop name> > <stop name> > …` | Sets the order of the stops of that day (step 4). |
| `pad \| <fraction>` | Sets the pad for every leg. |
| `window \| <day number> \| <HH:MM start> \| <HH:MM end>` | Sets the time window of that day. |

When Round is more than 1 and the state files exist, do not do step 1 again. Apply the changes in step 2, then do step 3 or step 4 again.

The state files keep each `value`, `dwell`, `drop` and `add` change for later rounds. The `pad`, `window` and `order` changes are not in the state files. Write them to `$WORKDIR/route-settings.json` when you apply them. At the start of each round after round 1, read that file and use its settings again.

## Steps

### 1. Discover
Plan one day at a time. Use the days from "Input". Each line of `Days` gives the start place and the end place of the day. A trip of one day has one line. For each day, run:

```
python3 <skill-dir>/scripts/plan.py discover --origin "<day start place>" \
    --destination "<day end place>" --mode <mode> \
    --state $WORKDIR/state-day<N>.json \
    --query "<query>" [--query "<query>" ...]
```

Give each query from "Input". When there is no query, give no `--query`. Then the script uses its default scenic searches: viewpoints, waterfalls, lakes, parks and trails.

This step does these three things:
- It turns the start and end places into coordinates.
- It calculates the base route.
- It finds candidates, each with its rating, review count, opening hours and an estimated `dwell_min`.

It prints the base duration, the distance and the number of candidates.

**A round trip.** When the day ends within 200 m of its start, for example a day out from home, the base route is the start point only. Its duration is 0. `discover` searches around the start point, and `detour_km` is the distance from the start. `progress` is the compass bearing from the start, so `build` puts the stops in one loop around the start. The loop goes clockwise, and the opening hours can need the other direction. Example: a loop from Kilburn reached Hyde Park Winter Wonderland at 09:55, before it opened at 10:00, and `build` removed it. When the direction is wrong, give an `order` line and build the day with step 4.

### 2. Rank
Open each state file. Add a top-level `"preferences"` key with the weights from "Input". The fallback scoring of the script then uses the weights. In round 1, do these steps for each candidate. In later rounds, do not do these steps again, because they can undo earlier change lines. Apply only the change lines.

1. **Set `value`.** Use your judgement and the weights. A higher value means the stop is worth more of the traveller's time. The default formula is in `references/value_formula.md`.
2. **Set `value` to 0 for each wrong candidate.** Text search prefers places near the route, but it also returns places far away. Set the value to 0 for these candidates:
   - a place far from the route. The `detour_km` field gives the distance from the route in km. Example: the query "historic harbour" on a Bristol walk returned Portsmouth Historic Dockyard, about 150 km away.
   - a duplicate of another candidate
   - a place with the same name in another region. Example: Yellowstone on a trip from British Columbia to Alberta.
   - each place in the skip list from "Input"

   Never skip this step. When the plan is over time, `build` removes the stop with the lowest value for each minute it costs. A far stop with a high value can stay in the plan while `build` removes short stops on the route.
3. **Set `dwell_min` from the traveller.** Use a multiple of 5. Do not keep the script defaults, because they use only the place type. Use the table "Dwell by place size and dwell style" in `references/value_formula.md`. The size of the place and the dwell style give the time. Examples: the script can give 90 min to a "viewpoint" tagged as a hiking area, when the viewpoint is a 10 min photo stop. A small arcade is a 5 min look for a short-stop traveller. This step usually makes room for many short stops.
4. **Include the real overhead in `dwell_min`:** parking, the walk in, toilets and queues. Do not add spare time to each stop. Spare time goes into unplanned blocks in the day.

Then apply each change line from `Changes`:
- `value`, `dwell` and `drop`: edit the candidate in the state file. If no candidate has that name, add the line to `Changes not applied`. For a `drop` on a day that step 4 builds, also remove the stop from the order of that day.
- `add`: find the place and add it to the state file of that day with this code:

  ```python
  import sys, json; sys.path.insert(0, "<skill-dir>/scripts")
  import providers, geo
  path = "<WORKDIR>/state-day<N>.json"
  state = json.load(open(path))
  pts = geo.decode_polyline(state["base_route"]["polyline"])
  near = pts[len(pts) // 2]
  p = providers.search_text("<place name and town>", lat=near[0], lng=near[1], max_results=1)[0]
  p["dwell_min"] = <dwell minutes>
  p["value"] = max([c.get("value") or 0 for c in state["candidates"]] + [1]) * 2
  p["detour_km"] = round(geo.min_dist_to_path_km(pts, p), 2)
  p["progress"] = round(geo.progress_fraction(pts, p), 4)
  state["candidates"].append(p)
  json.dump(state, open(path, "w"), indent=2)
  ```

  The added stop gets two times the highest value of the day, so `build` keeps it if it fits. When the line gives a target arrival, build the day with step 4, not step 3.
- `order`: build that day with step 4.
- `pad`: use the fraction for `--drive-pad-pct` in step 3, and for `pad_pct` in step 4.
- `window`: use the new start and end for that day.

### 3. Build
For each day with no fixed order, run:

```
python3 <skill-dir>/scripts/plan.py build --state $WORKDIR/state-day<N>.json \
    --start "YYYY-MM-DD HH:MM" --end "YYYY-MM-DD HH:MM" \
    --out $WORKDIR/plan-day<N>.json --drive-pad-pct <pad>
```

`build` does these things:
- It selects the stops that give the most value in the time window.
- It checks the real route times and the opening hours. It removes each stop that is closed at arrival or that moves the plan past the end time.
- It checks the opening hours in the local time of each place.
- It checks road hazards and the weather.
- When the plan is over time, it removes the stop with the lowest value for each minute it costs. While spare time remains, it adds back the best stops that fit.

**The pad.** Choose the pad from the mode and the traveller:
- driving: 0.25, the default
- walking on a relaxed trip: about 0.35. Use more for hills.
- `0` schedules on Google's raw times.
- Use a larger pad for difficult routes.

The pad is part of the times of each timeline entry. It is not one block at the end. Each `timeline` stop reports three times:
- `drive_min`: the leg time with the pad
- `drive_raw_min`: Google's own estimate
- `drive_pad_min`: the pad on that leg

The `final_leg` object reports the same three times for the last leg. The plan also reports `drive_pad_pct` and `drive_pad_total_min`. `buffer_min` is the unplanned time that remains in addition to the pads.

**Transit.** The Routes API does not accept stops between the start and the end of a transit route. For `mode=transit`, the timeline builder gets each leg in a separate request, with the real departure time of that leg. When Google finds no transit route for a leg, for example between two places a short walk apart, the leg uses walking. Each `timeline` entry and `final_leg` have a `leg_mode` field: `transit` or `walking`.

**Time zones.** `build` uses the Google Time Zone API.
- Give `--start` in the local time of the day's start place. Give `--end` in the local time of the day's end place.
- `build` corrects the time window when the route crosses a time zone.
- `build` gives the time of each stop in the local time of that stop. Each `timeline` entry has a `tz` field.
- The plan reports `window_min` (corrected), `buffer_min`, `arrive_tz` and `timezone.note`.
- If the Time Zone API is not available, `timezone.note` says that all times are in the local time of the start place only. Then correct the times by hand. Add the note to `Notes`.

**Parking (driving only).** For `mode=driving`, `build` routes each stop to its real car park, so the navigation ends in the car park. `providers.find_parking` finds the car park. `build` uses the car park only when it finds one of these two reliable matches:
- a named official car park within 700 m
- a nearby general parking place within 350 m

In other cases, `build` keeps the place's own pin. A matched car park shows as a `parking` field on the stop. Add each matched car park to `Notes`.

If `build` prints `"feasible": false` for a day, return STATUS INFEASIBLE with the reason that `build` gave. Never make a plan to replace it.

### 4. Build a day in a fixed order
Some stops have a fixed time or a fixed position. Examples: a hotel check-in, a service at a set time, a booked table, an `add` line with a target arrival, or an `order` line. For a day with such a stop, do not let `build` choose the stops. The greedy selection of `build` can remove or reorder them. Do these steps:

1. Set the `progress` field of each stop to its position in the order.
2. Build each segment between two fixed items with the timeline builder:

   ```python
   import sys, json; sys.path.insert(0, "<skill-dir>/scripts")
   import plan
   state = json.load(open("<WORKDIR>/state-day<N>.json"))
   route, timeline, arrive, total_min, final_leg = plan._build_timeline(
       <segment start place>, <segment end place>, ordered_stops, "<mode>",
       start_dt, pad_pct=<pad>)
   ```

   The start place and the end place are dicts with `lat` and `lng`, for example `state["origin"]`. `start_dt` is a `datetime` in the local time of the start place. For `mode=transit`, also give `origin_off=<the UTC offset of the start place, in seconds>`. The builder uses it to send each leg's departure time to Google in UTC. The default is 0, which is correct only for a start place on UTC, for example London in winter.
3. The timeline builder checks the opening hours at arrival only. For each stop, check that the arrival time plus `dwell_min` is before the closing time. When a stop closes too early, move it earlier in the order, or remove it and add it to the plan's `overflow`.
4. The timeline builder rounds the arrival at the end of each segment up to a 5-minute mark. When the segment ends at a fixed time, check that the rounded arrival is before the fixed time, with time to board or check in. When it is not, start the segment earlier or remove a stop.
5. Join the segments and write `$WORKDIR/plan-day<N>.json` with the keys that `build` writes: `feasible`, `mode`, `depart`, `arrive`, `buffer_min`, `drive_pad_pct`, `drive_pad_total_min`, `map_url`, `timeline`, `final_leg`, `overflow` and `hazards`. Remove the `_arrive_dt` key from each timeline entry first. Make `map_url` with `maps_url.build` (step 5). Make `hazards` with `hazards.check(state["base_route"], "YYYY-MM-DD")`.

### 5. Transit legs and map links
**Transit legs.** For each transit leg, get the real lines and departure times from the Routes API:

```python
import sys; sys.path.insert(0, "<skill-dir>/scripts")
import providers
def loc(p): return {"location": {"latLng": {"latitude": p["lat"], "longitude": p["lng"]}}}
body = {"origin": loc(<from place>), "destination": loc(<to place>),
        "travelMode": "TRANSIT", "departureTime": "<YYYY-MM-DDTHH:MM:SSZ in UTC>",
        "computeAlternativeRoutes": True}
r = providers._post(providers.ROUTES_URL, body, "routes.legs.steps.transitDetails")
```

The result gives the lines, the departure times, and the station or bus stop for each transfer. Record each transit leg in `Transit legs`. For each fixed train or bus, find the next service after it, and record it as the backup.

**Map links.** A Google Maps URL takes at most 9 waypoints. When a day has more than 9 stops, split the route into two or more maps at a clean break, for example a town halfway. Do not move the extra stops to `overflow`. Build the URL of each part with `maps_url.build(<part start>, <part end>, <part stops>, "<mode>")`. For `mode=transit`, Google Maps ignores the waypoints, so one link with stops shows a direct trip that skips them. Give one link for each leg: `maps_url.build_legs(<day start>, <day end>, <ordered stops>, "transit")` returns them in order. Each leg is one part. Always give the full Google Maps URL. Never use a link shortener, because a shortener sends the link through a redirect that Google does not support now.

## Answer a person
When a person asked for this directly, answer in plain words. Do not show the TRIP-ROUTE block or change lines, unless the person asks for them. Read each plan file, and give these parts, in this order:
1. **Map links.** Each link in full, as a link that the person can click and share.
2. **Timeline.** One table for each day: the depart and arrive times in local time, the stop, the time at the stop, and what to do there. Put each leg in its own row with the minutes and the pad, for example "64 min, including an 8 min pad". For transit legs, give the line, the station or bus stop, and the backup departure.
3. **Left out.** Each stop in the plan's `overflow`, with the reason.
4. **Spare time.** The pads in the legs, and the unplanned time in addition to them.
5. **Notes.** Time zone changes, car parks and the road hazards from `build`.
6. **What this route did not check.** Say that it did not check opening dates, seasonal closures, roadworks or meals. Offer the `trip-check` skill and the `trip-meals` skill for them, and the `trip-leaflet` skill for a phone-friendly page.
7. **The plan files**, with their paths.

When the STATUS is INFEASIBLE, say why in plain words. Then say which change would make the plan fit: a longer window, fewer stops or a faster mode. When the STATUS is BLOCKED, give the reason exactly as the script wrote it.

## Return a block
When a caller skill ran this skill, return this block and nothing else. Write every key in this order. Write `none` for an empty value, and `- none` for an empty list. Do not add keys. Each list item uses ` | ` between its fields. `<one of: X, Y>` means: write exactly one of the listed values.

```
TRIP-ROUTE
STATUS: <one of: FEASIBLE, INFEASIBLE, BLOCKED>
Reason: <why INFEASIBLE or BLOCKED>, or none
Round: <number>
Pad: <fraction>
Days:
- <day number> | <plan file path> | <number of stops> stops | arrive <HH:MM> <time zone> | buffer <minutes> min | pads <minutes> min
Map links:
- <day number> | <part number> | <full Google Maps URL>
Transit legs:
- <day number> | <boarding station or bus stop> > <exit station or bus stop> | <line> | depart <HH:MM> | backup <HH:MM>
Candidates set to 0:
- <candidate name> | <reason>
Changes applied:
- <change line>
Changes not applied:
- <change line> | <reason>
Notes:
- <a time zone note, a hazard note from build, or a matched car park>
```

STATUS values:
- `FEASIBLE`: each day has a plan file with `"feasible": true`.
- `INFEASIBLE`: `build` returned `"feasible": false` for one or more days. `Reason` gives the day and the reason from `build`.
- `BLOCKED`: a script stopped with an error, for example a missing API key. `Reason` gives the script's message.

Done when STATUS is FEASIBLE and each day in `Days` has a plan file. Also done when STATUS is INFEASIBLE or BLOCKED and `Reason` is not `none`.

## Notes
- `optimize.is_open_at` handles Google's code for "always open (24/7)". Google writes this code as one period that opens on day 0 at 00:00 and has no close. If `build` removes outdoor places that are open 24/7 as "closed at arrival", examine that logic first.
- The road hazard feeds work only for British Columbia (DriveBC) and Alberta (511). In other regions, `hazards.notes` asks for a manual check. trip-check does that check.
