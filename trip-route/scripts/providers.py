"""Google Maps Platform provider layer (MVP — Google only).

All HTTP via stdlib urllib (no pip deps). Reads GOOGLE_MAPS_API_KEY from env.
Designed as a swappable interface: a future open-stack provider can implement
the same functions (geocode/route/search/timezone) without touching callers.
"""
import json
import os
import urllib.request
import urllib.parse
import urllib.error

import geo

ROUTES_URL = "https://routes.googleapis.com/directions/v2:computeRoutes"
PLACES_TEXT_URL = "https://places.googleapis.com/v1/places:searchText"
GEOCODE_URL = "https://maps.googleapis.com/maps/api/geocode/json"
TIMEZONE_URL = "https://maps.googleapis.com/maps/api/timezone/json"

MODE_MAP = {
    "driving": "DRIVE",
    "drive": "DRIVE",
    "walking": "WALK",
    "walk": "WALK",
    "cycling": "BICYCLE",
    "bicycle": "BICYCLE",
    "bike": "BICYCLE",
    "transit": "TRANSIT",
}


class ProviderError(RuntimeError):
    pass


def api_key():
    k = os.environ.get("GOOGLE_MAPS_API_KEY", "").strip()
    if not k:
        raise ProviderError(
            "GOOGLE_MAPS_API_KEY not set. This MVP is Google-only — see "
            "references/api_setup.md to create and export a key."
        )
    return k


def _get(url, params):
    qs = urllib.parse.urlencode(params)
    req = urllib.request.Request(url + "?" + qs)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise ProviderError("HTTP %s: %s" % (e.code, e.read().decode()[:300]))


def _post(url, body, field_mask):
    data = json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    req.add_header("X-Goog-Api-Key", api_key())
    req.add_header("X-Goog-FieldMask", field_mask)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise ProviderError("HTTP %s: %s" % (e.code, e.read().decode()[:300]))


def geocode(address):
    """Address string -> {lat, lng, formatted}. Accepts 'lat,lng' directly."""
    parts = address.split(",")
    if len(parts) == 2:
        try:
            return {
                "lat": float(parts[0]),
                "lng": float(parts[1]),
                "formatted": address.strip(),
            }
        except ValueError:
            pass
    d = _get(GEOCODE_URL, {"address": address, "key": api_key()})
    if d.get("status") != "OK" or not d.get("results"):
        raise ProviderError("geocode failed for %r: %s" % (address, d.get("status")))
    r = d["results"][0]
    loc = r["geometry"]["location"]
    return {"lat": loc["lat"], "lng": loc["lng"], "formatted": r["formatted_address"]}


def reverse_admin(lat, lng):
    """Reverse-geocode to {country, region} short codes (e.g. CA / BC). Best effort."""
    d = _get(GEOCODE_URL, {"latlng": "%s,%s" % (lat, lng), "key": api_key()})
    country = region = None
    for res in d.get("results", []):
        for comp in res.get("address_components", []):
            types = comp.get("types", [])
            if "country" in types and not country:
                country = comp.get("short_name")
            if "administrative_area_level_1" in types and not region:
                region = comp.get("short_name")
        if country and region:
            break
    return {"country": country, "region": region}


def timezone(lat, lng, timestamp):
    d = _get(
        TIMEZONE_URL,
        {"location": "%s,%s" % (lat, lng), "timestamp": int(timestamp), "key": api_key()},
    )
    if d.get("status") != "OK":
        raise ProviderError("timezone failed: %s" % d.get("status"))
    return {
        "timeZoneId": d["timeZoneId"],
        "rawOffset": d["rawOffset"],
        "dstOffset": d["dstOffset"],
    }


def _dur_seconds(s):
    if s is None:
        return None
    if isinstance(s, (int, float)):
        return int(s)
    return int(str(s).rstrip("s") or 0)


def stitch_routes(routes):
    """Join consecutive one-leg routes into one route with one leg each."""
    pts = []
    for r in routes:
        seg = geo.decode_polyline(r.get("polyline", ""))
        pts += seg[1:] if pts and seg and seg[0] == pts[-1] else seg
    return {
        "duration_s": sum(r["duration_s"] or 0 for r in routes),
        "distance_m": sum(r["distance_m"] or 0 for r in routes),
        "legs": [leg for r in routes for leg in r["legs"]],
        "polyline": geo.encode_polyline(pts),
    }


def compute_route(origin, destination, waypoints=None, mode="driving",
                  departure_time=None):
    """origin/destination/waypoints are {lat,lng}. Returns route with per-leg timing.

    `departure_time` is an RFC 3339 UTC string ("2026-12-19T09:00:00Z"). It
    matters for transit, where the timetable sets the leg time.

    The Routes API refuses intermediate waypoints for TRANSIT. A transit route
    with stops is therefore asked for one leg at a time and stitched; every
    leg then uses `departure_time`, so a caller that knows when each leg
    starts should route the legs itself (plan._build_timeline does).
    """
    waypoints = waypoints or []
    travel_mode = MODE_MAP.get(mode.lower(), "DRIVE")

    if waypoints and travel_mode == "TRANSIT":
        pts = [origin] + list(waypoints) + [destination]
        return stitch_routes([
            compute_route(a, b, mode=mode, departure_time=departure_time)
            for a, b in zip(pts, pts[1:])
        ])

    def loc(p):
        return {"location": {"latLng": {"latitude": p["lat"], "longitude": p["lng"]}}}

    body = {
        "origin": loc(origin),
        "destination": loc(destination),
        "travelMode": travel_mode,
        "polylineQuality": "OVERVIEW",
    }
    if departure_time and travel_mode == "TRANSIT":
        body["departureTime"] = departure_time
    if waypoints:
        body["intermediates"] = [loc(w) for w in waypoints]
    fmask = (
        "routes.duration,routes.distanceMeters,"
        "routes.legs.duration,routes.legs.distanceMeters,"
        "routes.polyline.encodedPolyline"
    )
    d = _post(ROUTES_URL, body, fmask)
    if not d.get("routes"):
        raise ProviderError("no route found: %s" % json.dumps(d)[:300])
    r = d["routes"][0]
    legs = [
        {
            "duration_s": _dur_seconds(l.get("duration")),
            "distance_m": l.get("distanceMeters", 0),
        }
        for l in r.get("legs", [])
    ]
    return {
        "duration_s": _dur_seconds(r.get("duration")),
        "distance_m": r.get("distanceMeters", 0),
        "legs": legs,
        "polyline": r.get("polyline", {}).get("encodedPolyline", ""),
    }


def search_text(query, lat=None, lng=None, radius_m=30000, max_results=10):
    """Text search for places near a point. Returns normalized place dicts."""
    body = {"textQuery": query, "maxResultCount": max_results}
    if lat is not None and lng is not None:
        body["locationBias"] = {
            "circle": {
                "center": {"latitude": lat, "longitude": lng},
                "radius": float(radius_m),
            }
        }
    fmask = (
        "places.id,places.displayName,places.location,places.rating,"
        "places.userRatingCount,places.types,places.primaryType,"
        "places.regularOpeningHours,places.formattedAddress"
    )
    d = _post(PLACES_TEXT_URL, body, fmask)
    out = []
    for p in d.get("places", []):
        loc = p.get("location", {})
        out.append(
            {
                "id": p.get("id"),
                "name": (p.get("displayName") or {}).get("text"),
                "lat": loc.get("latitude"),
                "lng": loc.get("longitude"),
                "rating": p.get("rating"),
                "reviews": p.get("userRatingCount", 0),
                "types": p.get("types", []),
                "primary_type": p.get("primaryType"),
                "address": p.get("formattedAddress"),
                "opening_hours": p.get("regularOpeningHours"),
            }
        )
    return out


def _is_parking(place):
    name = (place.get("name") or "").lower()
    types = [t.lower() for t in place.get("types", [])]
    if (place.get("primary_type") or "").lower() == "parking":
        return True
    if any("parking" in t for t in types):
        return True
    return "parking" in name or "park & ride" in name or "park and ride" in name


def find_parking(name, lat, lng, radius_m=1500):
    """Find the parking lot to actually drive to for a stop, for driving routes.

    Returns {"lat","lng","name"} of the matched parking POI, or None when none
    is found / Places errors (caller then keeps the place pin). Two tiers:
      1. A name-scoped query ("<name> parking") whose RESULT NAME also reads as
         parking (e.g. 'Glenbow Ranch Public Parking') — trusted out to 700 m,
         enough to catch a lot down an access road while rejecting a tangential
         lot for a different facility on the far side of a large site.
      2. Otherwise the nearest generic parking POI, but only if clearly ADJACENT
         (<=350 m) — so we never snap to an unrelated parkade or a junk
         user-added pin a few blocks away.
    The wide search radius only biases discovery; the per-tier distance caps are
    what gate acceptance. When neither tier matches, return None and keep the
    place pin (which Google still routes to sensibly).
    """
    if lat is None or lng is None:
        return None
    from geo import haversine_km

    def nearest(query, max_m, require_parking_name):
        try:
            results = search_text(query, lat=lat, lng=lng, radius_m=radius_m)
        except Exception:
            return None
        best = None
        for r in results:
            if r.get("lat") is None or not _is_parking(r):
                continue
            if require_parking_name and "parking" not in (r.get("name") or "").lower():
                continue
            dist_m = haversine_km((lat, lng), (r["lat"], r["lng"])) * 1000
            if dist_m > max_m:
                continue
            if best is None or dist_m < best[0]:
                best = (dist_m, r)
        return best

    best = nearest("%s parking" % name, 700, True) if name else None
    if best is None:
        best = nearest("parking", 350, False)
    if best is None:
        return None
    r = best[1]
    return {"lat": r["lat"], "lng": r["lng"], "name": r.get("name")}
