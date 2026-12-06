"""Value scoring + stop selection (M3). Pure functions, no API calls."""
import math
from datetime import timedelta

# Average speed (km/h) by mode, for converting detour distance -> time estimate.
SPEED_KMH = {"driving": 70, "walking": 5, "cycling": 18, "transit": 40}


def default_value(place, prefs=None):
    """Generic value score. prefs = {type_keyword: multiplier} to tune taste.

    value = (rating/5) * log10(1+reviews) * product(matched preference weights)
    """
    prefs = prefs or {}
    rating = place.get("rating") or 0
    reviews = place.get("reviews") or 0
    base = (rating / 5.0) * math.log10(1 + reviews) if rating else 0.0
    hay = (" ".join(place.get("types", [])) + " " + (place.get("name") or "")).lower()
    weight = 1.0
    for key, mult in prefs.items():
        if key.lower() in hay:
            weight *= float(mult)
    return round(base * weight, 4)


def marginal_seconds(place, mode):
    """Rough added travel time for detouring off the route to this place (round trip)."""
    speed = SPEED_KMH.get(mode.lower(), 70)
    detour_km = place.get("detour_km", 0) or 0
    return int((2 * detour_km / speed) * 3600)


def cost_seconds(place, mode):
    return marginal_seconds(place, mode) + int(place.get("dwell_min", 30)) * 60


def greedy_select(candidates, slack_s, mode, max_waypoints=9, prefs=None):
    """Pick stops maximizing value within a time slack budget (knapsack-ish greedy).

    Returns (selected, overflow_with_reasons). Each candidate gets 'value' filled
    in if absent. Selection ordered by route progress.
    """
    scored = []
    for c in candidates:
        if c.get("value") is None:
            c["value"] = default_value(c, prefs)
        c["_cost_s"] = cost_seconds(c, mode)
        c["_ratio"] = c["value"] / c["_cost_s"] if c["_cost_s"] else 0
        scored.append(c)

    scored.sort(key=lambda x: x["_ratio"], reverse=True)
    selected, overflow, used = [], [], 0
    for c in scored:
        if (c.get("value") or 0) <= 0:
            # Value 0 means "dropped" (a wrong place, the skip list, a `drop`
            # line). Spare time must never let such a stop back in.
            c["drop_reason"] = c.get("drop_reason") or "value 0 (dropped)"
            overflow.append(c)
        elif len(selected) >= max_waypoints:
            c["drop_reason"] = "waypoint cap (%d) reached" % max_waypoints
            overflow.append(c)
        elif used + c["_cost_s"] <= slack_s:
            used += c["_cost_s"]
            selected.append(c)
        else:
            c["drop_reason"] = "does not fit time window"
            overflow.append(c)

    selected.sort(key=lambda x: x.get("progress", 0))
    return selected, overflow


def _google_day(dt):
    # Google Places New: 0=Sunday..6=Saturday. Python weekday(): Mon=0..Sun=6.
    return (dt.weekday() + 1) % 7


def is_open_at(place, dt):
    """True if place is open at datetime dt. Unknown hours -> True (assume open)."""
    oh = place.get("opening_hours")
    if not oh:
        return True
    periods = oh.get("periods")
    if not periods:
        return True
    # Google encodes "always open (24/7)" as a single period: open day 0 at
    # 00:00 with no close field. Such a period never matches a non-Sunday
    # g_day below, so detect it up front and treat the place as always open.
    for per in periods:
        o = per.get("open", {})
        if per.get("close") is None and o.get("hour", 0) == 0 and o.get("minute", 0) == 0:
            return True
    # 24h places sometimes encode a single period with open only.
    g_day = _google_day(dt)
    minute_of_day = dt.hour * 60 + dt.minute
    for per in periods:
        o = per.get("open", {})
        c = per.get("close")
        if o.get("day") != g_day:
            continue
        o_min = o.get("hour", 0) * 60 + o.get("minute", 0)
        if c is None:
            return True  # open with no close = open all day
        c_min = c.get("hour", 0) * 60 + c.get("minute", 0)
        if c.get("day") != g_day:  # closes next day; treat as open through end of day
            c_min = 24 * 60
        if o_min <= minute_of_day < c_min:
            return True
    return False
