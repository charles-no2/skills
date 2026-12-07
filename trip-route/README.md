# trip-route

An agent skill that turns a settled trip into timed plan files, one for each day. It finds candidate stops with Google Maps, ranks them, and fits them into the time window. It checks real route times, opening hours, time zones and road hazards.

It works on its own. Give it an origin, a destination or a city, a time window and a travel mode. It returns map links and a timetable for each day. `trip-planning` also runs this skill after `trip-intent`. It runs this skill again with change lines from `trip-meals`, `trip-check` or the traveller.

## Requirements

- Python 3. The scripts use the standard library only.
- A `GOOGLE_MAPS_API_KEY` environment variable. See `references/api_setup.md` for the setup.

## Files

- `SKILL.md`: the steps, the change line format, and the TRIP-ROUTE return block.
- `references/value_formula.md`: how the scripts score stops, and the dwell table.
- `references/api_setup.md`: how to set up the Google Maps key.
- `scripts/plan.py`: the planner command line (`plan.py discover`, then `plan.py build`).
- `scripts/`: the helper modules for routes, places, hazards, time zones and map links.
