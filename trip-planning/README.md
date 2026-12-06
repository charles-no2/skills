# trip-planning

An agent skill that plans timed trips. It handles two kinds of trip: a scenic drive between two points, and a day or overnight city trip on foot or by public transport. It finds stops, ranks them, and fits them into a time window. It then checks each stop against real opening hours, hazards and how much walking the day involves.

The skill uses the open Agent Skills layout: a `SKILL.md` file with `name` and `description` frontmatter, plus `scripts/` and `references/` folders.

## Install

- **Agent with skill support:** copy or symlink this folder into the agent's skills directory.
- **Agent without skill support:** tell the agent to read `SKILL.md` and follow it.

## Requirements

- Python 3. The scripts use the standard library only.
- A `GOOGLE_MAPS_API_KEY` environment variable. See `references/api_setup.md` for setup.
- A web search tool, for the checks before the plan is presented.

## Files

- `SKILL.md`: the workflow the agent follows.
- `references/planning_checklist.md`: the objective checks. Each item comes with the real planning mistake it prevents.
- `references/value_formula.md`: how stops are scored.
- `references/api_setup.md`: how to set up the Google Maps key.
- `scripts/`: the planner command line (`plan.py discover`, then `plan.py build`) and its helper modules.

## Companion skills

Install these side by side with this skill:
- `trip-leaflet` (`../trip-leaflet`) makes the end product: a phone-friendly HTML leaflet.
- `thought-experiment` (`../thought-experiment`) settles the trip style with the traveller when there is more than one reasonable way to do the trip.

Without them, the plan is shown as markdown, and the trip style is settled with a few direct questions.
