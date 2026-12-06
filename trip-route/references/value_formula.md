# Value Formula — how stops are scored (M3)

The planner ranks candidate stops by **value per unit of time cost** and packs
the highest-ratio stops into the time window. "Value" is generic and tunable.

## Default formula (scripts/optimize.py `default_value`)

```
value = (rating / 5) * log10(1 + reviews) * product(matched preference weights)
```

- `rating` (0–5) and `reviews` (count) come from Google Places.
- `log10(1 + reviews)` rewards well-known spots without letting a single
  mega-popular place dominate.
- **preference weights** is a `{type_keyword: multiplier}` map. If a keyword
  appears in the place's types or name, its multiplier is applied. Default 1.0.

Example weights from "I love waterfalls and hikes, not museums, hate crowds":
```json
{ "waterfall": 1.6, "hiking": 1.4, "trail": 1.4, "museum": 0.5 }
```
(Crowd-aversion can also be expressed by lowering weights on very-high-review
tourist spots, or by the agent assigning `value` directly per candidate.)

## Time cost (scripts/optimize.py)

```
cost_seconds = dwell_seconds + marginal_travel_seconds
marginal_travel_seconds ≈ 2 * detour_km / mode_speed   (round trip off route)
ratio = value / cost_seconds
```

Mode speeds (km/h): driving 70, cycling 18, walking 5, transit 40.

## Dwell defaults (scripts/places.py)

national_park 120, hiking/trail 90, museum 60, park 45, tourist_attraction 45,
lake 40, waterfall/natural_feature 30, viewpoint/lookout 15. Default 30.
Override `dwell_min` per candidate in the state file when you know better.

These defaults go by place type only. They know nothing about the traveller
or the size of the place. In step 2 of `trip-route`, replace them with the table below.

## Dwell by place size and dwell style

Time at a stop is personal. Set it from the traveller's dwell style
(checklist item A1 in `trip-intent`) and the size of the place, not from its type alone.
Include the walk in, toilets and queues.

| Place size | Examples | Short-stop explorer | Deep visitor |
|---|---|---|---|
| Glance | photo spot, small arcade, church pop-in, shopfront | 5–15 min | 15–30 min |
| Small | bakery or café stop, old-town lanes, small garden | 15–25 min | 30–45 min |
| Medium | viewpoint or tower with a climb, market, short trail | 25–40 min | 45–75 min |
| Large, immersive | museum ship, major museum, castle, big park | 90–120 min | 2–4 h |

The short-stop column comes from a real trip log (Bristol, Dec 2026):
an arcade took 3 min, the Old City 23 min, a bakery 17 min, a planned
tower visit about 30 min, and the SS Great Britain with its museum about
100 min. The deep-visitor column is an estimate. Adjust both from feedback.
If you do not know the dwell style, use the short-stop column and leave
larger unplanned blocks.

For a short-stop explorer, put the time this saves into unplanned blocks
and a side-quest list (checklist items B5 and B8 in `trip-check`), not into more fixed stops.

## Two ways to tune

1. **Weights** — set a top-level `"preferences": {...}` map in the state file;
   the script's fallback scoring applies it. Simplest.
2. **Direct scores** — the agent sets each candidate's `value` field explicitly
   in the state file, using judgement (uniqueness, user's exact wording,
   season, crowd-aversion). Most precise; overrides the default formula.

Selection is greedy by ratio, then stops are ordered by progress along the
route, then validated against real route timing and opening hours.
