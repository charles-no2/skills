---
name: trip-leaflet
description: Turn a finished trip plan into one self-contained, phone-friendly HTML page. The content stays the same for every trip. The presentation is designed for the destination, for example a ship's log for a harbour city or a broadsheet for an old town. The page has an intro, a "Before you go" to-do list, and a day-by-day timetable. Every stop has a photo and a Google Maps link. It also has map pins for every station and bus stop on the travel legs, and "if you run late" notes. Return one TRIP-LEAFLET block with fixed keys. Use after a trip plan is finished, for example by the trip-planning skill. Also use when someone asks for a travel guide page, an itinerary page or a leaflet for a trip.
compatibility: Python 3 (standard library only). Fetching photos and exact map links needs network access and a GOOGLE_MAPS_API_KEY with Places API (New) enabled. Without the key, the page still renders, with Google Maps search links and no photos.
---

# Trip Leaflet

This skill makes one HTML file that the traveller keeps on their phone. It works offline, apart from the web fonts and the map links.

- In this file, `<skill-dir>` means the folder that holds this SKILL.md.
- Write all trip files to a working folder, never to the skill folder.

## Input
You need a finished plan. For each day, the plan must give:
- the stops with their times
- the travel legs between them: the mode, the duration, and where the traveller boards and exits
- the fixed times: trains, bookings, services

Copy each time from the plan. Planned times are on 5-minute marks, for example 13:45. Only fixed times, such as trains, bookings and services, keep their real minute. Do not write a time to the minute that the plan did not give.
- the bookings and tickets that are needed

If the plan came from the `trip-planning` skill, also use its checklist result and its "Check on the day" list.

## Workflow

### 1. Write trip.json
Write `<workdir>/trip.json` in the format given in `references/trip-schema.md`. `examples/example-trip.json` is a short example.

Write for a relaxed reader standing on a pavement: short sentences, concrete details, no filler.

- **Intro.** Write two short paragraphs. The first says what makes the place itself. The second gives the shape of the trip: the areas, the order, and how the traveller gets around.
- **Key facts.** List 2–4 fixed times: arrival, check-in, any service or booking, the train home.
- **Each stop.** Write 2–4 sentences: what it is, why it matters, what to look for, and one practical tip. Add facts chips for the hours on the date, the cost and any booking. Add a `links` button for tickets when they can be bought ahead.
- **Each leg.** Give:
  - the mode
  - the duration
  - the **name of the station or bus stop** where the traveller boards, and where the traveller exits
  - the departure time and the backup departure
  - how to pay
- **Pins.** Give a `pin` for every point where the traveller boards, exits or transfers: a bus stop, station, pier or car park. Add `directions` (with mode `transit` or `walking`) for any leg that is not a short walk. A pin lets the traveller find the bus stop on the map, and not only the stop they are going to.
- **prep (the "Before you go" list).** Group the items. Use these groups when they apply:
  - **Book or buy ahead:** attraction tickets with timed entry, restaurant tables, train tickets, passes.
  - **Download:** a Google Maps offline area that covers every stop, this leaflet, the transport operator's app, and any audio guide. To get the offline area in Google Maps, tap your profile picture → Offline maps → Select your own map.
  - **Check before the day:** service and event times, and engineering works on the travel dates.
  - **Pack:** clothes for the forecast and the terrain, and the payment method the local transport takes.
  - **Check on the day:** closures of viewpoints and outdoor sites, live departure times for the one bus or train that matters, and the weather.

  Give each item a `when` label ("this week", "day before", "morning") and a link to the place where it gets done.
- **Notes.** Add an "If you run late" note: which fixed time matters most, and what to cut first. Add `left_out` for the places that were considered and dropped, each with a reason.
- **Side quests.** If the plan contains unplanned blocks, add a "Side quests" note for each day (`"id": "sidequests-sat"`). List optional places within about 10 min walk of the route. Give each place its walking time, why it is worth a look, and a map link, for example `[St Mary Redcliffe](https://www.google.com/maps/search/?api=1&query=…)`. Do not put them in the schedule. The traveller chooses on the day.
- **Footer.** Say where the hours, prices and photos came from.

### 2. Get places, photos and pins
```
python3 <skill-dir>/scripts/fetch_places.py <workdir>/trip.json [--width 800]
```
For each place, this step adds the address, a full Google Maps link, and a photo with its credit. It also adds a link for each pin. It updates trip.json in place. Run it again to retry entries that had network errors.

**Check each line the script prints.** Text search can match the wrong place:
- a bus stop on the wrong side of the road, or with the wrong stop letter
- a place with the same name in another city

Fix the `query`, or set `maps_url` or `lat`/`lng` by hand, then run the script again with `--refresh`.

Google requires the photo credit to stay on the page. The renderer keeps it there.

### 3. Design the presentation for this destination
The content and its order are fixed: the renderer always makes the same markup. The presentation is designed for each trip. Do not reuse the default look unless nothing suits the place better. Read `references/styles.md` first.
- **Choose one idea from the place.** Use what the destination is known for, and how people do this trip. Examples: a ship's log for a harbour city, a line diagram for a metro city, or a broadsheet for an old town. Other examples are field notes for mountains and postcards for a coast. `references/styles.md` has a table of starting points. Carry the one idea through the timeline, the stop cards and the to-do list.
- **Write a stylesheet.** Save it as `<workdir>/style.css` and set `theme.style`, `theme.style_file` and `theme.style_mode`. Use `extend` to restyle the default look, or `replace` for a different layout. `examples/style-harbour-log.css` (extend) and `examples/style-broadsheet.css` (replace) show both ways.
- **Hero picture.** Draw a simple SVG of the destination's landmarks as flat shapes: a skyline, a bridge, boats, hills. Use the guidance in the schema's "The hero SVG" section. If you cannot draw one, use a stop's photo (`"hero": {"place": "<id>"}`).
- **Colours and fonts.** Take them from the place: harbour teal, sandstone, alpine green, lagoon blue. Use a heading font with some character and a body font that is easy to read on a phone. Keep text contrast at least 4.5:1 in both light and dark mode. Choose Google Fonts that have weights 600 and 700, or set `google_fonts: false`.
- **Labels.** Optionally rename the section titles to suit the style, for example "Before you cast off". Keep them clear at a glance.
- **Keep the rules** in "Rules every style must keep" in `references/styles.md`. Nothing required may be hidden, small or hard to tap. Nothing may scroll sideways. Light and dark mode must both work. Never copy a real company's branding.

### 4. Render
```
python3 <skill-dir>/scripts/render.py <workdir>/trip.json -o <output>.html
```
Fix every warning the renderer prints:
- a stop with no photo
- a missing photo file
- a bus, train or other transit leg with no pins
- a missing prep list
- a map with more than 9 waypoints
- an output file over 4 MB
- a style file that hides something, or that loads from the web
- a map button label that does not say "map"

### 5. Check before you hand it over
- **Size.** Keep the file under about 3 MB. If it is larger, run `fetch_places.py` again with `--width 600 --refresh`.
- **Phone layout.** If a headless browser is available, take a screenshot at about 400–500 px wide, in both light and dark mode. Check that nothing scrolls sideways. Check that a reader can see and read the times, pins, buttons, to-do items and photo credits in your style. Here is an example with Chrome. `preferredColorScheme=1` is light and `0` is dark. Without the setting, Chrome follows the setting of the computer.
  `chrome --headless --blink-settings=preferredColorScheme=1 --screenshot=shot.png --window-size=500,2400 file:///path/to/page.html`
- **Links.** Every map link must be a full Google Maps URL. Never shorten a link: shorteners send it through a redirect that Google no longer supports.
- **Contents.** Spot-check that every stop has a map button and a photo, and every transit leg has its pins.

### 6. Deliver
- Give the user the file path.
- Tell the user how to keep the page on the phone. For example, the user sends the file to the phone and opens it in the browser. Or the user saves it in the Files app of the phone.
- The page holds booking details and the hotel name. Never publish it or upload it anywhere unless the user asks.

## Return
When a caller skill, for example `trip-planning`, ran this skill, return this block at the end of your message. When a person asked for the leaflet directly, step 6 "Deliver" is the answer. Do not return the block, unless the person asks for it. Write every key in this order. Write `none` for an empty value, and `- none` for an empty list. Do not add keys. Each list item uses ` | ` between its fields. `<one of: X, Y>` means: write exactly one of the listed values.

```
TRIP-LEAFLET
STATUS: <one of: DONE, WARNINGS, BLOCKED>
Reason: <why BLOCKED>, or none
File: <path to the HTML file>, or none
Size: <megabytes> MB
Style: <the one idea from the place, in one line>
Photos: <one of: yes, no key, partial>
Warnings:
- <renderer warning that is still open> | <reason it is still open>
Checks:
- size | <one of: PASS, FAIL>
- phone layout | <one of: PASS, FAIL, UNCHECKED>
- links | <one of: PASS, FAIL>
- contents | <one of: PASS, FAIL>
```

STATUS values:
- `DONE`: the file exists, `Warnings` is `- none`, and no check is FAIL.
- `WARNINGS`: the file exists, but one or more warnings are still open or one or more checks are FAIL.
- `BLOCKED`: no file exists. `Reason` gives the error.

`Photos` values:
- `yes`: every stop has a photo.
- `no key`: no GOOGLE_MAPS_API_KEY was set, so the page has no photos.
- `partial`: some stops have no photo.

Done when the block is written and STATUS agrees with the block.
