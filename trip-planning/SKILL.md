---
name: trip-planning
description: Plan a trip within a time window, either a scenic drive between two points or a day or overnight city trip on foot and public transport. First finds how the trip is usually done (sightseeing, shopping, food, nature and so on) and settles the traveller's style, with the companion thought-experiment skill when there is a real choice. Then finds, ranks and fits stops, checks the real opening hours, hazards and the traveller's walking load, and outputs a shareable Google Maps link, a depart/arrive timeline, the stops that did not fit, and a checklist of what to check on the day. The end product is a phone-friendly HTML leaflet, made with the companion trip-leaflet skill. Use when someone gives an origin, a destination or city, a start and end time, and a travel mode, and wants stops researched and scheduled. Needs Python 3 and a Google Maps API key.
compatibility: Python 3 (standard library only), network access, a GOOGLE_MAPS_API_KEY environment variable, and a web search tool for the reality checks.
---

# Trip Planning

This skill turns a rough trip idea into a realistic plan with timed stops. It works for any agent that can run shell commands and search the web.

- In this file, `<skill-dir>` means the folder that holds this SKILL.md.
- Run the scripts with `python3 <skill-dir>/scripts/plan.py …`.
- Write state files to a working or temp folder, never to the skill folder.

## Requirements
- Export `GOOGLE_MAPS_API_KEY`. Setup is in `references/api_setup.md`. If the key is missing, the scripts stop with a clear message. Pass that message on to the user. Never make up a plan without the key.
- Python 3 standard library only. Nothing to install.
- You need a web search tool for step 4b and the checklist. If you have none, give the user a list of the checks you could not do. Never mark them as passed.

## Inputs to collect
Get these before you run anything. Ask for any that are missing:
- origin
- destination, or the city for a city trip
- start time and end time
- travel mode: driving, walking, cycling or transit

Also ask, once per trip:
- **Pace, as two separate dials** (checklist item A1):
  - **Energy:** how much walking, how early the starts and how much rest. Ask for each trip.
  - **Dwell style:** many short looks and side quests, or a few long, deep visits. This is usually a stable personal habit. Read it from the saved preferences, and ask only if it is not saved.

  A "relaxed" trip is about energy. It can still have many short stops.
- **The hard deadline.** For example a return train, a flight or a check-in cut-off.
- **Where the base is.** The hotel, for an overnight trip.

**Timezones.** `build` is timezone-aware. It uses the Google Time Zone API.
- Pass `--start` in the origin's local time and `--end` in the destination's local time.
- `build` corrects the time budget for any timezone crossing.
- `build` gives each stop's time in that stop's local time.
- The plan reports `window_min` (corrected), `buffer_min`, `arrive_tz` and `timezone.note`. Each `timeline` entry has a `tz` field.
- Show each time with its zone, and mark the leg where the clock jumps.
- If the Time Zone API is not available, `timezone.note` says that the times are in origin-local time only. Correct them by hand in that case.

**Meals.** Plan a meal stop when the trip covers a normal meal time: about 07–09, 12–14 or 18–20.
- Ask the traveller's meal style once: packed lunch, quick casual or sit-down.
- The default is quick casual, about 30–35 min.
- Put the meal where the clock reaches a town with options. Research 1–2 named places.
- Check that each place fits the time. A popular place with no bookings can have a 45-min queue.
- If the traveller names a place they like, match its atmosphere, food quality and setting (look at photos and reviews), not its keywords. A café that sells sandwiches is not a match for a lively brunch diner. A casual menu in a room that feels like a pub or a fine-dining restaurant is not a match for a street-food taste.

## Workflow

### 1. Understand the trip and the traveller
Do this before you discover any stops.

#### 1a. Read what is saved
If your environment keeps information between sessions (a memory store, a preferences file or a project notes file), read the traveller's saved tastes from it. Examples: likes waterfalls, avoids crowds, wants short walks, likes slow mornings, explores in short bursts with side quests.

#### 1b. Find out how this trip is usually done
Search the web for how people usually travel from the origin to this destination, and what they go there for. Look at both ends:
- **The destination:** what it is known for, and the usual ways to spend the time there. Typical trip styles: sightseeing and landmarks, history and heritage, food and markets, shopping, nature and outdoors, culture and museums, nightlife and events, seasonal events (for example Christmas markets).
- **The origin:** what the traveller already has at home. Rank higher what the destination does better or uniquely. Rank lower what the origin already does better.
  Example: from London, Bristol's general museums rank low, because London's are better. Its harbour, Brunel's ship and Clifton rank high, because London has nothing like them.
- **How people get there and around:** day trip or overnight, train and walk or car, and anything that needs booking.

Write the result as 2–5 distinct **trip styles**. For each one, give 2–3 anchor places and what it demands: walking, money, bookings, evening hours.

#### 1c. Settle the trip style
- **One style clearly dominates, or the traveller already said what they want:** state the style and your reasons in one line. Then go on.
- **Two or more styles are reasonable:** run the **thought-experiment** skill (`../thought-experiment/SKILL.md`, usually in the same skills folder as this one). Pass it:
  - **Context:** the origin, the destination, the dates, the deadline, and the styles from step 1b with their anchor places.
  - **The proposed idea:** your best guess at the mix of styles for this traveller.
  - **Prior knowledge:** the saved preferences from step 1a. Use them to write better guesses and to pick the first case. Still ask the cases: a taste from an earlier trip can fail on this one. Example: on the Bristol trip, "a relaxing trip" was read as long stays at fewer stops. The traveller wanted low walking with many short stops.

  Good gaps to test: the share of each style, the energy for this trip, the evening plans, and the budget. A case such as "Assume Saturday is the harbour and Brunel's ship, and Sunday morning is two hours of shopping in Cabot Circus. Would you accept it?" settles several gaps at once.
- **No one can answer** (a run with no live user): use the most common style, adjusted by the saved preferences. Mark it as an assumption in the output.

If the thought-experiment skill is not installed, ask 1–3 short questions instead. Put a concrete case in each one, with your guess.

#### 1d. Turn the result into inputs
- Turn the settled style into **search queries** for step 2, for example `--query "independent shops" --query "historic harbour"`.
- Turn the tastes into a map of preference weights, for example `{"waterfall": 1.5, "hiking": 1.3, "museum": 0.6}`. Each weight multiplies a place's value.
- Set the two pace dials (checklist item A1).
- If your environment keeps information between sessions, save the new lasting preferences there, including any saved preference an answer overrode. If it does not, tell the user which preferences to note for next time.
- Keep personal tastes separate from the objective checklist in step 4c.

### 2. Discover
```
python3 <skill-dir>/scripts/plan.py discover --origin "<O>" --destination "<D>" \
    --mode <mode> --state <workdir>/state.json \
    [--query "<search text>" ...]
```
Each `--query` comes from the trip style (step 1d). Without `--query`, the script uses its default scenic searches: viewpoints, waterfalls, lakes, parks and trails. For a city trip, put the city's name in each query (`"historic harbour Bristol"`). The search only prefers places near the route. It does not exclude far ones: a bare "historic harbour" on a Bristol walk returned Portsmouth Historic Dockyard, about 150 km away. Set far matches to value 0 in step 3.
This step:
- turns the origin and destination into coordinates
- calculates the base route
- finds candidate stops, with ratings, review counts, opening hours and an estimated time at each stop (`dwell_min`)

It prints the base duration, the distance and the number of candidates.

### 3. Rank by value
Open `state.json`. Set the `value` field for each candidate, using your judgement and the preference weights. A higher value means the stop is more worth the time. The default formula is in `references/value_formula.md`.
- To make the script's fallback scoring use the tastes, add a top-level `"preferences": {...}` map.
- If you know a better stop length, set `dwell_min`.

Fix these two problems:
- **Set `value` to 0 for off-route and wrongly matched candidates.** Text search returns far-away places, duplicates and places with the same name in another region (example: Yellowstone on a BC → Alberta trip). Give them a value of 0.
  If you do not, the plan can collapse. When the plan is over time, `build` drops the stop with the lowest value. A high-value stop with a long detour then survives while short on-route stops are cut.
- **Set `dwell_min` from the traveller, not the defaults.** The script's defaults go by place type only. Use the table "Dwell by place size and dwell style" in `references/value_formula.md`: the size of the place and the traveller's dwell style decide the time. For example, a "viewpoint" tagged as a hiking area can get 90 min when it is a 10-min photo stop, and a small arcade is a 5-min look for a short-stop explorer. This is usually what makes room for many quick stops.

### 4. Build the plan
```
python3 <skill-dir>/scripts/plan.py build --state <workdir>/state.json \
    --start "YYYY-MM-DD HH:MM" --end "YYYY-MM-DD HH:MM" \
    --out <workdir>/plan.json [--drive-pad-pct 0.25]
```
What `build` does:
- Selects the stops that give the most value within the time window.
- Checks the real route times and the opening hours. It drops stops that are closed at arrival or that push the plan past the end time.
- Checks road hazards and the weather.
- Corrects itself. When the plan is over time, it drops the stop with the worst value for its time. While spare time remains, it adds back the best stops that fit.
- Checks opening hours in each place's local time.

**Travel padding.**
- `build` adds `--drive-pad-pct` (default 25%) to every travel leg. This covers slowdowns and short photo stops.
- The pad is part of each timeline entry's times. It is not one block at the end.
- Each `timeline` stop reports three times: `drive_min` (with the pad), `drive_raw_min` (Google's own estimate) and `drive_pad_min` (the pad on that leg).
- The `final_leg` object reports the same times for the last leg to the destination.
- The plan also reports `drive_pad_pct` and `drive_pad_total_min` (the total pad).
- `buffer_min` is the remaining unplanned time, on top of the pads.
- Use a larger pad for difficult routes. For a relaxed walking trip, use about 35%, and more for hills. Use `0` to schedule on Google's raw times.

### 4a. Multi-day trips and city trips on foot or by transit
- **Plan one day at a time.** Each day starts and ends at the base, or at the arrival or departure station.
- **For transit and train times**, query the Routes API with `travelMode: TRANSIT`, a `departureTime`, and the field mask `routes.legs.steps.transitDetails`. This returns the real lines, departure times and the next service after each one. Record a backup departure for every fixed train or bus.
- **When the order is fixed, do not let `build` choose stops.** Fixed items include a hotel check-in, a service at a set time or a booked table. Greedy selection can drop or reorder them. Use these steps instead:
  1. Set each stop's `progress` field to its position in the order.
  2. Build each segment between fixed items with the timeline builder:
     ```python
     import sys; sys.path.insert(0, "<skill-dir>/scripts")
     import plan
     route, timeline, arrive, total_min, final_leg = plan._build_timeline(
         origin, dest, ordered_stops, "walking", start_dt, pad_pct=0.35)
     ```
  3. Check every segment by hand against opening hours. Use arrival time plus `dwell_min`, because the builder checks hours at arrival only.

### 4b. Check each stop in the real world (required before you present the plan)
The `discover` data can be out of date. Check each final stop:
- **Is it open on the trip date?** Search the operator's status page for:
  - seasonal opening dates: boardwalks, mountain roads and gondolas often open in late June and close in early autumn
  - temporary closures: maintenance, fire, flood, "closed for 2026", a roof leak
  - real seasonal hours: Google Places often lists summer hours all year

  Never assume a stop is "usually open by now".
- **Match hazards to this stop and its arrival time.** A general "Hwy 1 construction" warning is not enough. Check the road authority for timed or full closures on the exact section. For trains, check the operator's engineering works for the date. Add any delay to the travel time.
- **Protect places with fixed closing times.** Put museums, historic sites and last-ride gondolas early in the day, with margin. Check their hours against a realistic late arrival, not the planned arrival.
- **Make `dwell` include the real overhead:** parking, the walk in, toilets and time to look around. Keep this realistic. Put extra time into unplanned blocks in the day, not into each stop.

After these checks, change values or stop lengths, then run `build` again.

### 4c. Run the planning checklist (required before you present the plan)
Open `references/planning_checklist.md` and check every item against the plan.
- The checklist holds the objective points that apply to any trip. Examples are the walking load, keeping evenings near the base, a rest mid-afternoon, a realistic start on day 2, spare time in the day, a backup for viewpoints, and the meal setting.
- Mark each item PASS, FIXED or N/A.
- Fix the plan before you present it, then build it again.
- When a trip teaches a new objective lesson, add it to the checklist, with the real problem that it prevents.

### 5. Present the output
Read `plan.json` and present:
- **O1. Map link.** Show `map_url` as a link the user can click and share.
  - A Google Maps URL takes at most 9 waypoints. If there are more, split the route into several maps at a clean break, such as a town halfway. Do not move the extra stops to overflow.
  - Build each part's URL with `maps_url.build(legOrigin, legDest, legStops, mode)`.
  - Give the full Google Maps URL. Never use a link shortener, because shorteners send the link through a redirect that Google no longer supports.
  - **Parking (driving only).** For `mode=driving`, `build` routes each stop to its real car park, found by `providers.find_parking`, so navigation ends in the car park. It does this only when the match is reliable:
    - a named official car park within 700 m, or
    - a nearby generic parking place within 350 m.

    Otherwise it keeps the place's own pin. Matched car parks appear as a `parking` field on the stop. Show the car park's name in O2, and add any access problems found in 4b.
- **O2. Timeline table.** Include these columns:
  - depart and arrive times
  - the stop
  - its location
  - the time at the stop (`dwell_min`)
  - what to do there
  - what is needed before arrival: passes, bookings, fees, season dates, and whether it is open on the date (checked, not assumed)

  Put each travel leg in its own row (from → to, depart and arrive times, minutes). Show the minutes with the pad included, for example "64 min, including an 8-min pad". Take the last leg from `final_leg`. Show times in each entry's own zone (`tz`). Include meal stops as rows.
- **O3. Overflow.** List each stop that did not fit, with the reason it was dropped.
- **Hazards.** Show `hazards.road_events`, `weather` and any `notes`. Where the region has no hazard feed connected, search the local road authority and the weather forecast.
- **Checklist.** Give the result of step 4c: the FIXED and flagged items with one line each, then "all other items pass". Then add a **Check on the day** list: viewpoint closures, the weather, transport engineering works, and the backup train or route.
- **Slack.** State both types of spare time:
  - the pads already in the travel legs (`drive_pad_total_min`, at `drive_pad_pct`)
  - the unplanned `buffer_min` on top of the pads
- If `feasible` is false, state the reason plainly. Never make up a plan.

### 6. Make the trip leaflet (the end product)
After the user accepts the plan, turn it into a phone-friendly, single-file HTML leaflet with the **trip-leaflet** skill. It is a separate skill, usually installed in the same skills folder as this one (`../trip-leaflet/SKILL.md`). Follow its workflow.

Hand it the following from this plan:
- **Every stop:** the times, what to do there, the hours on the date, the cost and the booking.
- **Every travel leg:** the mode, the duration, the departure time and the backup departure, how to pay, and the **named stop or station where the traveller gets on, gets off or changes**. These become map pins.
- **The prep list (checklist D3):** what to book or buy ahead, what to download, what to confirm, what to pack, and what to check on the day.
- **The side quests (checklist B8):** the optional nearby places for each unplanned block, with walking times. They become a "Side quests" note.
- **The notes:** the "If you run late" advice, the overflow list as "left out", and the sources.

If the trip-leaflet skill is not installed, present the plan as markdown (step 5). Tell the user that the leaflet needs the trip-leaflet skill.

## Notes
- A Google Maps URL takes at most 9 waypoints. Split the route across several maps rather than drop stops.
- `optimize.is_open_at` handles Google's code for "always open (24/7)". This is a single period that opens on day 0 at 00:00 and has no close. If outdoor spots that are open 24/7 are wrongly dropped as "closed at arrival", check that logic first.
- The build checks opening hours **at arrival only**. Always check arrival plus `dwell_min` against the closing time.
- Road hazard feeds are connected only for British Columbia (DriveBC) and Alberta (511). Everywhere else, the plan asks for a manual check: search the local road authority's website.
- The scoring formula is in `references/value_formula.md`. API setup is in `references/api_setup.md`. The objective checklist is in `references/planning_checklist.md`.
