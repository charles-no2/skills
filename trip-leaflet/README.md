# trip-leaflet

An agent skill that turns a trip plan into a single HTML page that works well on a phone. The content is the same for every trip. The presentation is designed for the place: for example a ship's log for a harbour city, or a broadsheet for an old town.

The page includes:
- an intro
- a "Before you go" to-do list with checkboxes
- a day-by-day timetable with a photo and a Google Maps link for every stop
- map pins for every station and bus stop on the travel legs
- "If you run late" notes

It pairs with the `trip-planning` skill, but it works with any finished plan.

## Install
- **Agent with skill support:** copy or symlink this folder into the agent's skills directory.
- **Agent without skill support:** tell the agent to read `SKILL.md` and follow it.

## Quick start
```
cp examples/example-trip.json /tmp/trip/trip.json
python3 scripts/fetch_places.py /tmp/trip/trip.json   # needs GOOGLE_MAPS_API_KEY
python3 scripts/render.py /tmp/trip/trip.json -o /tmp/trip/leaflet.html
```

## Files
- `SKILL.md`: the workflow: writing, fetching, design, rendering and checks.
- `references/trip-schema.md`: the trip.json format.
- `references/styles.md`: how to design a presentation style for a place: the markup, the rules, and style ideas.
- `examples/example-trip.json`: a short example.
- `examples/style-harbour-log.css`, `examples/style-broadsheet.css`: two example styles, one that extends the default look and one that replaces it.
- `scripts/fetch_places.py`: fills in Google Maps links, addresses and photos.
- `scripts/render.py`: builds the self-contained HTML file.
