"""Hazard / weather / accessibility checks along the route corridor.

Region-aware. Free feeds only (no key). For regions without a wired feed,
returns a 'manual_check' note so the agent can web-search the local authority.
"""
import json
import urllib.request
import urllib.parse
import urllib.error

import geo
import providers

WEATHER_CODES = {
    0: "clear", 1: "mainly clear", 2: "partly cloudy", 3: "overcast",
    45: "fog", 48: "rime fog", 51: "light drizzle", 53: "drizzle",
    55: "heavy drizzle", 61: "light rain", 63: "rain", 65: "heavy rain",
    66: "freezing rain", 67: "heavy freezing rain", 71: "light snow",
    73: "snow", 75: "heavy snow", 77: "snow grains", 80: "rain showers",
    81: "rain showers", 82: "violent rain showers", 85: "snow showers",
    86: "heavy snow showers", 95: "thunderstorm", 96: "thunderstorm w/ hail",
    99: "thunderstorm w/ heavy hail",
}


def _get_json(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": "trip-planner/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def _bbox(points, pad=0.1):
    lats = [p[0] for p in points]
    lngs = [p[1] for p in points]
    return (min(lngs) - pad, min(lats) - pad, max(lngs) + pad, max(lats) + pad)


def drivebc_events(points):
    """DriveBC Open511 road events within the route bbox."""
    w, s, e, n = _bbox(points)
    url = "https://api.open511.gov.bc.ca/events?" + urllib.parse.urlencode(
        {"format": "json", "bbox": "%s,%s,%s,%s" % (w, s, e, n)}
    )
    try:
        d = _get_json(url)
    except (urllib.error.URLError, ValueError):
        return []
    out = []
    for ev in d.get("events", []):
        out.append(
            {
                "source": "DriveBC",
                "severity": ev.get("severity"),
                "headline": ev.get("headline"),
                "roads": [r.get("name") for r in ev.get("roads", [])],
                "status": ev.get("status"),
            }
        )
    return out


def alberta_events(points):
    """511 Alberta road events, filtered to near the corridor."""
    try:
        d = _get_json("https://511.alberta.ca/api/v2/get/event?format=json&lang=en")
    except (urllib.error.URLError, ValueError):
        return []
    if not isinstance(d, list):
        return []
    out = []
    for ev in d:
        lat, lng = ev.get("Latitude"), ev.get("Longitude")
        if lat is None or lng is None:
            continue
        if geo.min_dist_to_path_km(points, {"lat": lat, "lng": lng}) > 15:
            continue
        out.append(
            {
                "source": "511 Alberta",
                "severity": ev.get("Severity"),
                "headline": ev.get("Description") or ev.get("EventType"),
                "roads": [ev.get("RoadwayName")],
                "status": ev.get("IsFullClosure") and "CLOSED" or "active",
            }
        )
    return out


def weather(points, date_str):
    """Open-Meteo daily forecast at start, middle, end points for the trip date."""
    samples, n = [], len(points)
    idxs = sorted(set([0, n // 2, n - 1])) if n else []
    for i in idxs:
        lat, lng = points[i]
        url = "https://api.open-meteo.com/v1/forecast?" + urllib.parse.urlencode(
            {
                "latitude": lat,
                "longitude": lng,
                "daily": "weathercode,temperature_2m_max,temperature_2m_min,"
                "precipitation_probability_max,wind_speed_10m_max",
                "timezone": "auto",
                "start_date": date_str,
                "end_date": date_str,
            }
        )
        try:
            d = _get_json(url)
            daily = d.get("daily", {})
            code = (daily.get("weathercode") or [None])[0]
            samples.append(
                {
                    "point": [round(lat, 3), round(lng, 3)],
                    "summary": WEATHER_CODES.get(code, "unknown"),
                    "temp_max_c": (daily.get("temperature_2m_max") or [None])[0],
                    "temp_min_c": (daily.get("temperature_2m_min") or [None])[0],
                    "precip_prob_pct": (daily.get("precipitation_probability_max") or [None])[0],
                    "wind_max_kmh": (daily.get("wind_speed_10m_max") or [None])[0],
                }
            )
        except (urllib.error.URLError, ValueError):
            continue
    return samples


def check(base_route, date_str):
    """Run all region-appropriate hazard checks. Returns a structured report."""
    pts = geo.decode_polyline(base_route["polyline"])
    if not pts:
        return {"road_events": [], "weather": [], "notes": ["no route geometry"]}

    # Detect regions touched by sampling endpoints + midpoint.
    regions = set()
    for i in sorted(set([0, len(pts) // 2, len(pts) - 1])):
        try:
            a = providers.reverse_admin(*pts[i])
            regions.add((a.get("country"), a.get("region")))
        except providers.ProviderError:
            pass

    road_events, notes = [], []
    handled = False
    for country, region in regions:
        if country == "CA" and region == "BC":
            road_events += drivebc_events(pts)
            handled = True
        elif country == "CA" and region == "AB":
            road_events += alberta_events(pts)
            handled = True
    if not handled:
        notes.append(
            "No wired road-hazard feed for regions %s — recommend a manual "
            "web check of the local road authority." % sorted(regions)
        )

    return {
        "regions": sorted([r for r in regions if any(r)]),
        "road_events": road_events,
        "weather": weather(pts, date_str),
        "notes": notes,
    }
