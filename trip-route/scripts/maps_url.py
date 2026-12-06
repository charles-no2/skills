"""Build a shareable Google Maps directions URL (O1)."""
import urllib.parse

MODE_PARAM = {
    "driving": "driving", "drive": "driving",
    "walking": "walking", "walk": "walking",
    "cycling": "bicycling", "bicycle": "bicycling", "bike": "bicycling",
    "transit": "transit",
}


def _pt(p, prefer_parking=False):
    """Prefer a human place id/name if present, else lat,lng.

    When `prefer_parking` (driving routes) and the point carries a resolved
    `parking` lot ({lat,lng}), pin to the lot's coordinates so navigation ends
    in the parking area rather than at a center-of-place pin.
    """
    if prefer_parking and p.get("parking"):
        pk = p["parking"]
        return "%s,%s" % (pk["lat"], pk["lng"])
    if p.get("name") and p.get("address"):
        return "%s, %s" % (p["name"], p["address"])
    if p.get("name"):
        return p["name"]
    return "%s,%s" % (p["lat"], p["lng"])


def build(origin, destination, waypoints, mode="driving"):
    """origin/destination/waypoints are dicts with lat/lng (and optional name/
    address). For driving routes, any point with a resolved `parking` lot is
    pinned to that lot's coordinates (see plan.py / providers.find_parking)."""
    driving = MODE_PARAM.get(mode.lower(), "driving") == "driving"
    params = {
        "api": "1",
        "origin": _pt(origin, driving),
        "destination": _pt(destination, driving),
        "travelmode": MODE_PARAM.get(mode.lower(), "driving"),
    }
    base = "https://www.google.com/maps/dir/?" + urllib.parse.urlencode(params)
    if waypoints:
        wp = "|".join(_pt(w, driving) for w in waypoints)
        base += "&waypoints=" + urllib.parse.quote(wp, safe="")
    return base


def build_legs(origin, destination, stops, mode="transit"):
    """One directions URL for each leg: origin > stop 1 > ... > destination.

    Google Maps ignores waypoints on transit directions, so a transit day
    needs a link for each leg. Returns a list of URLs in leg order."""
    pts = [origin] + list(stops) + [destination]
    return [build(a, b, [], mode) for a, b in zip(pts, pts[1:])]
