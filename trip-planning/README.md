# trip-planning

An agent skill that plans timed trips. It handles two kinds of trip: a scenic drive between two points, and a city trip of one or more days on foot or by public transport.

This skill runs the other trip skills in order and passes the return block of each skill to the next one:

1. `trip-intent` settles the trip and the traveller: the inputs, the pace and the trip style.
2. `trip-route` finds candidate stops, ranks them and fits them into the time window. It writes one plan file for each day.
3. `trip-meals` picks a named place for each meal window.
4. `trip-check` checks each stop against real opening dates, hours and hazards, and checks the shape of each day. Failed items go back to `trip-route` as change lines, for up to 3 rounds.
5. The plan goes to the traveller to accept.
6. `trip-leaflet` makes the end product: a phone-friendly HTML leaflet.

Each skill returns one block with fixed keys, for example `TRIP-INTENT` or `TRIP-ROUTE`. The block format is in the `## Return` section of each skill.

The skills use the open Agent Skills layout: a `SKILL.md` file with `name` and `description` frontmatter, plus `scripts/` and `references/` folders.

## Install

Copy or symlink all trip skill folders and `thought-experiment` into the agent's skills directory, side by side. The skills refer to each other by relative path, for example `../trip-route/SKILL.md`.

If the agent has no skill support, tell the agent to read `SKILL.md` and follow it.

## Requirements

- Python 3. The scripts in `trip-route` use the standard library only.
- A `GOOGLE_MAPS_API_KEY` environment variable. See `trip-route/references/api_setup.md` for the setup.
- A web search tool, for `trip-intent`, `trip-meals` and `trip-check`.

## Files

- `SKILL.md`: the sequence of stages, the guardrails and the final report.
- `references/planning_checklist.md`: the output checks (section D), and a table that shows which skill owns each other section of the checklist.
