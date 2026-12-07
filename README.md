# skills

Agent skills that work with any coding agent that can read a `SKILL.md` file and run shell commands. Nothing here depends on one particular agent.

| Skill | What it does |
|---|---|
| [`trip-planning`](trip-planning/) | Plans a scenic drive or a city trip of one or more days in a time window. It runs the trip skills below in order, from the first idea to the leaflet. Each of those skills also works on its own. |
| [`trip-intent`](trip-intent/) | Settles the trip and the traveller: the inputs, the pace and the trip style. |
| [`trip-route`](trip-route/) | Finds, ranks and fits stops into the time window with Google Maps, and writes one plan file for each day. Needs Python 3 and a Google Maps API key. |
| [`trip-meals`](trip-meals/) | Picks named places to eat for each meal window of a trip or a route, from a plan in any form. |
| [`trip-check`](trip-check/) | Checks a plan in any form against real opening dates, hours and hazards, and checks the shape of each day. |
| [`trip-leaflet`](trip-leaflet/) | Turns a finished plan into one phone-friendly HTML page. The content is fixed: a to-do list, a timetable, and map links for every stop and bus stop. The presentation is designed for the place. |
| [`thought-experiment`](thought-experiment/) | Finds what someone actually wants by asking whether they would accept concrete cases, one question at a time. `trip-intent` uses it to settle the trip style. |

## Install

Copy or symlink each skill folder into your agent's skills directory. Keep all the folders side by side, because the trip skills refer to each other by relative path. If your agent has no skill support, tell it to read the skill's `SKILL.md` and follow it.

## Requirements

- Python 3, standard library only.
- For `trip-route` and photo lookups in `trip-leaflet`: a `GOOGLE_MAPS_API_KEY` with Places API (New), Routes API and Geocoding API enabled. Time Zone API is recommended. See [`trip-route/references/api_setup.md`](trip-route/references/api_setup.md).
