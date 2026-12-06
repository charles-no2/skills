# Google Maps API Setup — First-Time Guide

One-time setup so the trip-planning skill can route, find scenic places, and
read opening hours / ratings. ~10 minutes.

> The key is required. Without it the scripts stop with a setup message.
> A no-key fallback is planned but not built yet (see bottom).

---

## What you're creating

One Google Maps Platform **API key**, restricted to a few APIs, with a quota
cap so it can never run up a surprise bill.

## APIs to enable

| API | why | needed? |
|-----|-----|---------|
| **Routes API** (or legacy **Directions API**) | route + travel/leg timing | ✅ must |
| **Places API (New)** | scenic spots, rating, review count, hours | ✅ must |
| **Geocoding API** | place name → lat,lng | ✅ must |
| **Time Zone API** | correct depart/arrive across time zones | ⬜ recommended |
| Roads / Distance Matrix | not used in v1 | ❌ skip |

(Routes API is the newer replacement for Directions — pick Routes if you're
starting fresh.)

## Step-by-step

```
1. Go to  console.cloud.google.com
2. Create a project → name it "trip-planner"
3. Billing → link a billing account (CARD REQUIRED to activate —
   personal use stays inside the free monthly quota, ~$0)
4. APIs & Services → Library → enable each:
      - Routes API   (or Directions API)
      - Places API (New)
      - Geocoding API
      - Time Zone API   (optional but recommended)
5. APIs & Services → Credentials → Create credentials → API key
6. Copy the key (looks like  AIza...)
```

## Lock the key down (the "permissions")

Edit the key right after creating it:

1. **API restrictions** → "Restrict key" → select ONLY the APIs you enabled
   above. (Do NOT leave it unrestricted.)
2. **Application restrictions** → set to **None**.
   - The skill runs locally/CLI with no fixed IP or referrer, so IP/referrer
     restriction won't work. Because of "None", the key MUST stay secret —
     never commit it, never put it in client-side code.
3. **Quota caps** → APIs & Services → each API → Quotas → set a daily cap
   (e.g. 500 requests/day). Runaway usage then just stops, no surprise bill.

## Give the key to the skill

Store it as an environment variable — never in code or git:

```bash
export GOOGLE_MAPS_API_KEY="AIza...your-key..."
```

Add that line to your shell profile (`~/.zshrc`) to persist it.

The skill reads `GOOGLE_MAPS_API_KEY` from the environment automatically.

## Verify it works

```bash
curl "https://maps.googleapis.com/maps/api/geocode/json?address=Banff,AB&key=$GOOGLE_MAPS_API_KEY"
```
A JSON response with `"status": "OK"` and coordinates = key is live.

## Cost notes

- Each enabled API has a **free monthly quota** — personal trip planning
  stays well within it (effectively $0/month).
- A **card is still required** to activate billing, even if never charged.
- The quota caps above are your safety net against accidental overuse.

## Required for MVP

The current version (MVP) is **Google-only** — a working
`GOOGLE_MAPS_API_KEY` is required. If it's missing, the skill stops and
points you back to this guide rather than running in a degraded mode.

## Future: no-key fallback (not in MVP)

A planned future expansion lets the skill run with **no key / no card** via
a free open stack. Not available yet — listed here so you know it's coming:

| capability | open-stack provider | key/card |
|------------|--------------------|----------|
| routing | OpenRouteService (free key) or OSRM | free key, no card |
| geocoding | Nominatim (OpenStreetMap) | none |
| places / hours | Overpass (OSM) + web search | none |

Trade-off: weaker popularity/ratings and patchier opening hours than Google.
