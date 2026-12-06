# Presentation styles

The content of a leaflet is fixed. Its presentation changes with the place.

- **Fixed:** what the page holds and in what order. The renderer makes the same markup for every trip. The order is intro, "Before you go", the days, then the notes. Every stop has its map button and photo credit, and every transit leg has its pins.
- **Free:** how it looks. Each trip gets its own stylesheet, which can change the layout as well as the colours: a timeline drawn as a metro line, stop cards as postcards, times as a ship's log.

## How to set a style

In trip.json:

```jsonc
"theme": {
  "style": "harbour-log",           // a name; it becomes <body data-style="harbour-log">
  "style_file": "style.css",        // your stylesheet, relative to trip.json
  "style_mode": "extend",           // "extend": add to the default look (the default)
                                    // "replace": start from the core rules only
  "colors": {"primary": "#123b4a"}, // still works; your stylesheet can use the variables
  "heading_font": "Courier Prime", "body_font": "Source Sans 3"
},
"labels": {                          // optional words around the content
  "prep_title": "Before you cast off",
  "prep_intro": "Tick each one off. Ticks are saved on this phone.",
  "nav_prep": "Prep",
  "map_button": "Open in Google Maps",
  "left_out_title": "Left on the quay",
  "nav_left_out": "Left out"
}
```

- Use **extend** to change the look while keeping the default spacing. This is usually enough.
- Use **replace** for a different layout. Only the core rules stay: the colour and font variables, no sideways scroll, focus rings, the to-do tick, and reduced motion. You must then style every element below.
- Keep the labels plain enough to understand at a glance. A themed word is fine ("Before you cast off"). A riddle is not. `map_button` must still say "map". The renderer warns if it does not.

## The markup to style

Every page has this structure. Class names and ids are stable. Do not rely on anything else.

```
body[data-style]
  header.hero
    svg.sky | img.sky.photo                  hero picture (optional)
    div.head > h1, p.sub
  div.intro > p…, ul.keys > li > b (time), span (what)
  nav > div > a…                              sticky section menu
  section#prep
    div.dayhead > h2, p
    div.cols > div.box > h3, ul.todo > li > input[type=checkbox], label (text, a, span.due)
  section#<day id>                            one for each day
    div.dayhead > h2, p (route map links)
    p.daysub                                  (optional)
    ol
      li.leg[data-mode=walk|bus|train|…]
        span.t                                time
        div > p (span.mode, text), span.pins > a.pin, a.pin.route
      li.stop[data-place=<place id>]
        div.when > span.t (start), span.e (end)
        div.card
          figure > img, figcaption (photo credit)
          div.txt > p.kind, h3, p…, dl > div > dt, dd, div.btns > a.btn, a.btn.alt
  section#notes > div.cols > div.box#<note id> > h3, ul > li
  footer > p…
```

CSS variables you can use: `--primary`, `--primary-text`, `--accent`, `--pin`, `--soft`, `--bg`, `--card`, `--ink`, `--mute`, `--line`, `--hero-ink`, `--heading-font`, `--body-font`.

Useful hooks:
- `li.leg[data-mode="bus"]` styles each kind of travel leg differently.
- `li.stop[data-place="ssgb"]` marks one special stop.
- A CSS `counter` on `li.stop` numbers the stops.
- Add patterns and decoration with inline `data:image/svg+xml,…` backgrounds and `::before` / `::after`.

## Rules every style must keep

The renderer cannot check all of these. Check them in the screenshots (SKILL.md step 5).

1. **Nothing required is hidden.** That means times, the stop and leg text, the map buttons, the pins, the prep items with their ticks and due labels, the photo credits and the footer. Hide only decoration. The renderer warns about any `display:none`, `visibility:hidden`, `opacity:0` or `font-size:0` outside `@media print`.
2. **Readable on a phone in the street.** Body text 16 px or more. Contrast of at least 4.5:1 in both light and dark mode. Pins and buttons at least 44 px tall to tap.
3. **No sideways scrolling** at 360 px wide. Test at 500 px in a headless browser, which is the narrowest it renders, and check that nothing has a fixed width over 360 px.
4. **Light and dark both work.** Use `light-dark(…)` or the variables. Do not hard-code a white page.
5. **Offline.** No `@import` and no `url(https://…)`. Fonts come from the `heading_font` / `body_font` settings only. The renderer warns about either.
6. **Evoke the place. Do not copy anyone's brand.** A metro-line timeline is fine. A copy of a real transport operator's map, logo, roundel or typeface is not. The same applies to tourist boards, museums and railway companies.
7. **Motion is gentle and optional.** Animate only decoration, inside `@media (prefers-reduced-motion: no-preference)`.

## Choosing a style

Start from what the place is known for and how this trip is done: the trip style from the trip-planning skill, if it was used. Then pick one strong idea and carry it through the timeline, the cards and the to-do list. Three small ideas fighting each other look worse than one carried through.

Starting points: mix them, or invent a new one.

| Place | Idea | What changes |
|---|---|---|
| Port or harbour city | **Ship's log** | Ruled-paper background. Times in a typewriter or monospace face. Legs as log entries ("10:15 · Ferry · Wapping Wharf"). Rope or chain dividers. Compass-point pins. |
| Big city with a metro | **Line diagram** | The day as one thick coloured line down the left. Stops as station dots, with interchange rings where a leg changes mode. Leg colours by `data-mode`. A plain sans-serif with signage-style headings. |
| Old town, heritage, cathedral city | **Broadsheet guidebook** | Serif type. Drop caps on the first paragraph of each stop. Thin double rules. Photos in a sepia or duotone frame (CSS `filter` on `figure img`). Small caps for times. |
| Mountains, national park, road trip through nature | **Trail guide / field notes** | Contour-line background pattern. Ranger-badge chips for times. Legs as trail markers with distance. Kraft-paper tones in light mode, night-forest tones in dark mode. |
| Long scenic drive | **Road atlas** | Route-shield chips for the drive legs. Mileposts as times. A dashed centre line as the timeline. Fold-out panel cards. |
| Beach, island, coast | **Postcards** | Stop cards as postcards, with a slight tilt, a white border and a stamp-shaped time badge. Notes as handwritten-style cards. Sea-glass colours. |
| Food city, market town | **Menu** | Each day as a menu: stop names with dotted leaders to the time, and short descriptions in italics. Meals stand out. Prep list as "Before you order". |
| Winter, Christmas markets | **Advent / festive** | Numbered doors as stop counters. Warm lamp glow (`.lamp`) in the hero. Deep green and red with gold, kept at 4.5:1 contrast. |
| Art city, design-led city | **Gallery labels** | A lot of white space. Each stop card styled like a museum wall label: title, "kind" as the medium line, facts as the details line. |

## A small example

`examples/style-harbour-log.css` extends the default look into a ship's log for a harbour city. Read it for the technique: a variable-driven palette, a ruled-paper background as an inline SVG, monospace times, and a drawn line linking the stops.
