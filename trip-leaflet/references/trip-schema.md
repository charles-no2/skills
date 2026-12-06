# trip.json schema

One JSON file describes the whole leaflet. `scripts/render.py` turns it into the page. A short working example is in `examples/example-trip.json`.

## Text formatting

Every text field is escaped first, then two formats are allowed:
- `**bold**`
- `[label](https://…)`, where the URL starts with `https:`, `http:`, `tel:` or `mailto:`

Raw HTML is shown as plain text, never run.

## Places and pins: how a location becomes a Google Maps link

A **place** is an entry in `places`, keyed by a short id such as `"ssgb"`. A stop points at a place by its id.

| field | set by | meaning |
|---|---|---|
| `query` | you | Text to search on Google Maps, for example `"SS Great Britain, Bristol"`. |
| `name` | you, or the fetch script | Display name. |
| `address`, `place_id`, `lat`, `lng` | fetch script | The match from Google. |
| `maps_url` | fetch script, or you | Full Google Maps link to the place. Never a shortened link. |
| `photo` | fetch script, or you | Image path, relative to the trip.json folder. Set it to `false` to skip the photo. |
| `photo_credit` | fetch script, or you | Text shown on the photo, for example `"Photo: A. Person, via Google Maps"`. |
| `resolved` | fetch script | What Google matched. Check it against what you meant. |

A **pin** is a link on a travel leg to a point that is not a stop: a bus stop, a station, a ferry pier, a car park. It has a `label`, plus one of these:
- `place`: a place id
- `query`: the fetch script turns it into `maps_url`, `place_id`, `lat`, `lng` and `resolved`
- `lat` + `lng`
- `maps_url`

When a pin has no `maps_url`, the page uses a Google Maps search link.

Directions and day maps take `from` / `to` / `origin` / `destination` / `waypoints`. Each value is either a place id or free text such as `"Queen Square, Bristol"`. A place id becomes "Name, address" in the link.

## Top level

```jsonc
{
  "title": "Bristol, overnight",            // page title and main heading
  "subtitle": "Sat 5 – Sun 6 Dec 2026 · …",  // optional
  "lang": "en-GB",                           // optional, default "en"
  "area_center": {"lat": 51.45, "lng": -2.59}, // optional: biases the fetch script's searches to this area
  "hero": {                                   // optional picture band at the top
    "svg_file": "hero.svg",                  // OR "image": "photos/x.jpg" OR "place": "<place id>"
    "alt": "What the picture shows"
  },
  "theme": {                                  // optional; see "Theme" below
    "style": "harbour-log",                  // a name: <body data-style="harbour-log">
    "style_file": "style.css",               // the trip's own stylesheet; see references/styles.md
    "style_mode": "extend",                  // "extend" the default look, or "replace" it
    "colors": {"primary": "#0d4f5c"},
    "heading_font": "Zilla Slab", "body_font": "Source Sans 3", "google_fonts": true
  },
  "labels": {"prep_title": "Before you cast off"},  // optional words around the content; see references/styles.md
  "intro": ["paragraph", "paragraph"],
  "key_facts": [{"label": "11:02 Sat", "text": "arrive at Bristol Parkway"}],   // 2–4 fixed times
  "places": {"<id>": {…place…}},
  "prep": [ …groups… ],                       // the "Before you go" to-do list, shown before the days
  "days": [ …days… ],
  "notes": [{"id": "late", "title": "If you run late", "nav": "If you run late", "items": ["…"]},
            {"id": "sidequests-sat", "title": "Side quests: Saturday", "nav": "Side quests", "items": ["**Dry dock** · 2 min from the ship · …"]}],
  "left_out": [{"name": "M Shed", "why": "pop in if the ship takes less time"}],
  "footer": "Where the hours, prices and photos came from."  // a string or a list of paragraphs
}
```

## prep: the "Before you go" to-do list

The list appears after the intro and before the first day. Each item has a checkbox, and ticks are saved in the browser on that device.

```jsonc
"prep": [
  {"group": "Book or buy ahead", "items": [
    {"text": "**SS Great Britain** tickets for Sunday 10:00", "when": "this week",
     "link": {"label": "ssgreatbritain.org", "url": "https://www.ssgreatbritain.org/"}}
  ]},
  {"group": "Download", "items": [ … ]},
  {"group": "Check before the day", "items": [ … ]},
  {"group": "Pack", "items": [ … ]},
  {"group": "Check on the day", "items": [ … ]}
]
```

- `when` is optional. It is a short due label: "this week", "day before", "morning".
- `link` is optional. It can be a URL string, or `{label, url}`.

## days

```jsonc
{
  "id": "saturday", "title": "Saturday", "nav": "Sat",   // nav is optional: a short label for the menu
  "subtitle": "optional line under the heading",
  "maps": [                                               // route maps for parts of the day: 9 waypoints at most each
    {"label": "Harbour map", "origin": "<id or text>", "destination": "<id or text>",
     "waypoints": ["<id>", "<id>"], "mode": "walking"},
    {"label": "Custom map", "url": "https://www.google.com/maps/dir/…"}
  ],
  "items": [ …legs and stops, in time order… ]
}
```

### leg: travel between stops

```jsonc
{"type": "leg", "time": "15:00", "mode": "bus",
 "text": "Walk 9 min to the **Triangle West** stop. Take **bus 8 or 5** (10 min) to **Clifton Village**. Pay by contactless.",
 "pins": [
   {"label": "Triangle West bus stop", "query": "Triangle West bus stop, Queens Road, Bristol"},
   {"label": "Clifton Village bus stop", "query": "Clifton Village bus stop, Bristol"}
 ],
 "directions": {"from": "cabot", "to": "arcade", "mode": "transit", "label": "Bus route"}}
```

- `mode` is one of walk, bus, train, tram, metro, subway, ferry, coach, drive, taxi, cycle, transit, cable car or flight. It is shown as a small label.
- `pins` link to every point where the traveller boards, exits or transfers. The renderer warns when a bus, train, tram, metro, ferry or coach leg has no pins.
- `directions` is optional. It adds a route link. Its `mode` is walking, driving, bicycling or transit.

### stop: a place to spend time

```jsonc
{"type": "stop", "place": "ssgb", "start": "10:15", "end": "12:15",
 "title": "Brunel's SS Great Britain",         // optional, defaults to the place name
 "kind": "Museum ship · 2 hours",               // small line above the title
 "body": ["2–4 sentences: what it is, why it matters, what to look for, one tip."],
 "facts": [["Hours", "10:00–16:00 (winter)"], ["Tickets", "book online"]],
 "links": [{"label": "Book tickets", "url": "https://…"}]}   // optional extra buttons
```

## Theme

The presentation of each trip is designed for the place: a stylesheet in `theme.style_file`, written to the markup and rules in `references/styles.md`. This section covers the simpler settings, which also work without a stylesheet.

`theme.colors` changes CSS colour variables. A value can be a hex colour, or `light-dark(<light>,<dark>)` to set a colour for each mode. The page follows the phone's light or dark setting.

| variable | default | used for |
|---|---|---|
| `primary` | `#0d4f5c` | hero band, buttons, rules |
| `primary-text` | `light-dark(#0d4f5c,#7fd1c7)` | small coloured labels |
| `accent` | `light-dark(#8a5f00,#ffcc33)` | stop times, focus rings |
| `pin` | `#ffcc33` | the map-pin dot |
| `soft` | `light-dark(#e6f1f1,#12303a)` | boxes and chips |
| `bg`, `card`, `ink`, `mute`, `line`, `hero-ink` | see `render.py` | page, card, text, muted text, borders, subtitle in the hero |

Text must keep a contrast ratio of at least 4.5:1 against its background, in both light and dark mode.

Fonts are Google Fonts names, made of letters, digits and spaces. Set `"google_fonts": false` to use system fonts only. The page then makes no outside requests apart from the map links.

## The hero SVG

When you draw the hero picture as an SVG:
- Give the root `<svg>` a `viewBox` (for example `0 0 1200 420`) and `preserveAspectRatio="xMidYMax slice"`.
- Do not put a `class` on the root element. The renderer adds one.
- Draw flat shapes, with no text and no scripts. The renderer removes any `<script>`.
- Elements with `class="lamp"` glow gently, unless the reader has asked their device for reduced motion.
