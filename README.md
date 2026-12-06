# skills

Agent skills that work with any coding agent that can read a `SKILL.md` file and run shell commands. Nothing here depends on one particular agent.

| Skill | What it does |
|---|---|
| [`trip-planning`](trip-planning/) | Plans a scenic drive or a day or overnight city trip within a time window. It first finds how the trip is usually done, then finds, ranks and fits stops, and checks real opening hours, hazards and walking load against a planning checklist. Needs Python 3 and a Google Maps API key. |
| [`trip-leaflet`](trip-leaflet/) | Turns a finished plan into one phone-friendly HTML page. The content is fixed: a to-do list, a timetable, and map links for every stop and bus stop. The presentation is designed for the place. |
| [`thought-experiment`](thought-experiment/) | Finds what someone actually wants by asking whether they would accept concrete cases, one question at a time. `trip-planning` uses it to settle the trip style. |

## Install

Copy or symlink each skill folder into your agent's skills directory. Keep the three folders side by side, because `trip-planning` refers to the other two by relative path. If your agent has no skill support, tell it to read the skill's `SKILL.md` and follow it.

## Requirements

- Python 3, standard library only.
- For `trip-planning` and photo lookups in `trip-leaflet`: a `GOOGLE_MAPS_API_KEY` with Places API (New), Routes API and Geocoding API enabled. Time Zone API is recommended. See [`trip-planning/references/api_setup.md`](trip-planning/references/api_setup.md).
