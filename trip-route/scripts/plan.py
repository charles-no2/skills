"""Trip-planner orchestrator (CLI). Two stages so the agent can inject judgement.

  Stage 1  discover : geocode + base route + scenic candidates -> state JSON
            (the agent then tunes each candidate's "value" using preferences, M2/M3)
  Stage 2  build    : select within the time window, validate hours, check
            hazards, build the shareable link + timeline -> plan JSON

Usage:
  python plan.py discover --origin "Vancouver, BC" --destination "Banff, AB" \
      --mode driving --state .trip_state/state.json
  python plan.py build --state .trip_state/state.json \
      --start "2026-07-10 08:00" --end "2026-07-10 20:00" \
      --out .trip_state/plan.json
"""
import argparse
import json
import os
from datetime import datetime, timedelta

import geo
import providers
import places as places_mod
import optimize
import hazards as hazards_mod
import maps_url


def _parse_time(s):
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            continue
    raise SystemExit("bad time %r (use 'YYYY-MM-DD HH:MM')" % s)


def _hm(dt):
    return dt.strftime("%H:%M")


# Planned times land on 5-minute marks (13:45, not 13:42). A time to the
# minute reads as a promise the day cannot keep. Rounding is always UP, so it
# only ever adds slack.
STEP_MIN = 5


def _ceil_step(dt):
    """Round a datetime up to the next STEP_MIN mark on the clock."""
    if dt.second or dt.microsecond:
        dt = dt.replace(second=0, microsecond=0) + timedelta(minutes=1)
    return dt + timedelta(minutes=(-dt.minute) % STEP_MIN)


def _write(path, obj):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w") as f:
        json.dump(obj, f, indent=2)


# A day that ends within this distance of its start is a round trip.
ROUND_TRIP_KM = 0.2


def _is_round_trip(origin, dest):
    return geo.haversine_km((origin["lat"], origin["lng"]),
                            (dest["lat"], dest["lng"])) < ROUND_TRIP_KM


def _base_route(origin, dest, mode):
    """The route with no stops. A round trip has none: Google returns no route
    from a point to itself. Its base is the start point alone, so candidates
    are searched around the start and `detour_km` is the distance from it."""
    if _is_round_trip(origin, dest):
        return {"duration_s": 0, "distance_m": 0,
                "legs": [{"duration_s": 0, "distance_m": 0}],
                "polyline": geo.encode_polyline([(origin["lat"], origin["lng"])])}
    return providers.compute_route(origin, dest, mode=mode)


def cmd_discover(args):
    origin = providers.geocode(args.origin)
    dest = providers.geocode(args.destination)
    base = _base_route(origin, dest, args.mode)
    cands = places_mod.discover(base, queries=args.query or None)
    state = {
        "origin": origin,
        "destination": dest,
        "mode": args.mode,
        "base_route": base,
        "candidates": cands,
    }
    _write(args.state, state)
    print(json.dumps({
        "base_duration_min": round((base["duration_s"] or 0) / 60),
        "base_distance_km": round((base["distance_m"] or 0) / 1000, 1),
        "num_candidates": len(cands),
        "state_file": args.state,
        "note": "Tune each candidate's 'value' in the state file using user "
                "preferences, then run: plan.py build",
    }, indent=2))


def _build_timeline(origin, dest, selected, mode, start, tz_off=None, origin_off=0,
                    pad_pct=0.0):
    """Real route through ordered stops; returns
    (route, timeline, arrive_dest, total_min, final_leg).

    `start` and the returned naive datetimes are in the ORIGIN's local clock
    (elapsed time from start). When `tz_off` is given (a function place->(off_s,
    zone_id)), each entry also carries the stop's own LOCAL wall-clock — both
    for display and so opening-hours are checked in the place's local time.
    `arrive_dest` is returned naive (origin clock); the caller localizes it.

    `pad_pct` inflates EVERY drive leg by that fraction so each leg carries its
    own contingency for roadwork + quick roadside photo stops — the budget is
    baked into each entry's arrive/depart, not pooled at the end. Each stop
    entry reports its inbound `drive_min` (padded), `drive_raw_min` (Google's
    estimate), and `drive_pad_min` (the slack baked in); `final_leg` carries the
    same for the last hop into the destination.

    Each arrival and departure is rounded up to a STEP_MIN mark. The extra
    minutes of an arrival count as pad (`drive_min` and `drive_pad_min` grow);
    the extra minutes of a departure count as dwell (`dwell_min` grows). So
    when `start` is on a mark, every leg and every stop is a multiple of
    STEP_MIN. Time-zone offsets are whole multiples of 15 min, so local
    clocks stay on the marks too.
    """
    transit = providers.MODE_MAP.get(mode.lower()) == "TRANSIT"
    points = [origin] + list(selected) + [dest]
    leg_modes = []
    if transit:
        # Routes API takes no waypoints for TRANSIT, and a timetable makes each
        # leg's time depend on when it starts. So route each leg on its own,
        # at its real departure time, inside the loop below.
        routes = []

        def leg_at(i, t):
            utc = t - timedelta(seconds=origin_off)
            a, b = points[i], points[i + 1]
            try:
                r = providers.compute_route(
                    a, b, mode=mode,
                    departure_time=utc.strftime("%Y-%m-%dT%H:%M:%SZ"))
                leg_modes.append("transit")
            except providers.ProviderError:
                # Two points a short walk apart have no transit route.
                r = providers.compute_route(a, b, mode="walking")
                leg_modes.append("walking")
            routes.append(r)
            return r["legs"][0]
    else:
        route = providers.compute_route(origin, dest, waypoints=selected, mode=mode)
        legs = route["legs"]

        def leg_at(i, t):
            return legs[i] if i < len(legs) else {"duration_s": 0, "distance_m": 0}

    def pad(sec):
        return int(round((sec or 0) * (1 + pad_pct)))

    timeline, t = [], start
    for i, stop in enumerate(selected):
        leg = leg_at(i, t)
        raw_s = leg["duration_s"] or 0
        arrive = _ceil_step(t + timedelta(seconds=pad(raw_s)))
        depart = _ceil_step(arrive + timedelta(minutes=stop.get("dwell_min", 30)))
        drive_min = round((arrive - t).total_seconds() / 60)
        off, zone = (tz_off(stop) if tz_off else (origin_off, None))
        shift = timedelta(seconds=off - origin_off)
        local_arrive, local_depart = arrive + shift, depart + shift
        timeline.append({
            "stop": stop.get("name"),
            "location": "%s,%s" % (stop["lat"], stop["lng"]),
            "drive_min": drive_min,
            "drive_raw_min": round(raw_s / 60),
            "drive_pad_min": drive_min - round(raw_s / 60),
            "arrive": _hm(local_arrive),
            "depart": _hm(local_depart),
            "tz": zone,
            "dwell_min": round((depart - arrive).total_seconds() / 60),
            "rating": stop.get("rating"),
            "reviews": stop.get("reviews"),
            "_arrive_dt": local_arrive,   # local — used for opening-hours check
        })
        if transit:
            timeline[-1]["leg_mode"] = leg_modes[-1]
        t = depart
    if transit:
        last_leg = leg_at(len(selected), t)
        route = providers.stitch_routes(routes)
    else:
        last_leg = legs[len(selected)] if len(selected) < len(legs) else (
            legs[-1] if legs else {"duration_s": 0})
    last_raw = last_leg.get("duration_s", 0) or 0
    arrive_dest = _ceil_step(t + timedelta(seconds=pad(last_raw)))
    total_min = round((arrive_dest - start).total_seconds() / 60)
    last_min = round((arrive_dest - t).total_seconds() / 60)
    final_leg = {
        "to": dest.get("formatted", "destination"),
        "drive_min": last_min,
        "drive_raw_min": round(last_raw / 60),
        "drive_pad_min": last_min - round(last_raw / 60),
    }
    if transit:
        final_leg["leg_mode"] = leg_modes[-1]
    return route, timeline, arrive_dest, total_min, final_leg


def _tz_offsets(origin, dest, candidates, start):
    """Resolve timezone offsets (seconds) for origin/dest and a per-place lookup.

    Returns (origin_off, dest_off, origin_zone, dest_zone, tz_off, note). `tz_off`
    is a cached function place->(offset_s, zone_id). On any failure it degrades
    gracefully to a single-zone (naive) world and explains why in `note`.
    """
    ts = int((start - datetime(1970, 1, 1)).total_seconds())
    cache, note = {}, None

    def lookup(lat, lng):
        key = (round(lat, 3), round(lng, 3))
        if key not in cache:
            tzd = providers.timezone(lat, lng, ts)
            cache[key] = (tzd["rawOffset"] + tzd["dstOffset"], tzd["timeZoneId"])
        return cache[key]

    try:
        origin_off, origin_zone = lookup(origin["lat"], origin["lng"])
        dest_off, dest_zone = lookup(dest["lat"], dest["lng"])
    except Exception as e:  # no network / API off — fall back to naive single clock
        return 0, 0, None, None, None, "timezone lookup unavailable (%s); times " \
            "shown in origin local time only" % type(e).__name__

    def tz_off(place):
        try:
            return lookup(place["lat"], place["lng"])
        except Exception:
            return origin_off, origin_zone

    if dest_off != origin_off:
        note = "Route crosses a timezone: start is %s, end is %s. Window and " \
            "elapsed budget are corrected; each stop's time is its own local " \
            "clock." % (origin_zone, dest_zone)
    return origin_off, dest_off, origin_zone, dest_zone, tz_off, note


def cmd_build(args):
    with open(args.state) as f:
        state = json.load(f)
    origin, dest = state["origin"], state["destination"]
    mode, base = state["mode"], state["base_route"]
    start, end = _parse_time(args.start), _parse_time(args.end)
    base_s = base["duration_s"] or 0
    cands = state.get("candidates", [])

    # Timezone correction: start is origin-local, end is dest-local. The true
    # elapsed budget subtracts the offset gained/lost crossing zones.
    origin_off, dest_off, origin_zone, dest_zone, tz_off, tz_note = _tz_offsets(
        origin, dest, cands, start)
    window_s = (end - start).total_seconds() - (dest_off - origin_off)

    # Feasibility gate: can we even cover origin->destination in the window?
    if base_s > window_s:
        plan = {
            "feasible": False,
            "reason": "Even with no stops, origin->destination takes %d min but "
                      "the window is only %d min." % (round(base_s / 60), round(window_s / 60)),
            "map_url": maps_url.build(origin, dest, [], mode),
            "timeline": [], "overflow": cands,
        }
        _write(args.out, plan)
        print(json.dumps({"feasible": False, "reason": plan["reason"]}, indent=2))
        return

    prefs = state.get("preferences") or {}
    pad_pct = max(0.0, getattr(args, "drive_pad_pct", 0.25))
    # Greedy's first cut should already see the padded base leg, so it doesn't
    # over-select stops that the padded repair loop would only have to drop.
    slack_s = window_s - int(round(base_s * (1 + pad_pct)))
    selected, overflow = optimize.greedy_select(
        cands, slack_s, mode, max_waypoints=9, prefs=prefs)

    def tl(sel):
        return _build_timeline(origin, dest, sel, mode, start, tz_off, origin_off,
                               pad_pct)

    # Phase 1 — repair to feasibility: while over the window drop the worst
    # value-per-time stop (NOT lowest raw value — that wrongly keeps expensive
    # high-detour stops); drop any stop closed at its real local arrival.
    route = timeline = final_leg = None
    arrive_dest, total_min = start + timedelta(seconds=base_s), round(base_s / 60)
    closed_out = []  # ids of stops dropped for being closed (never re-add these)
    while selected:
        route, timeline, arrive_dest, total_min, final_leg = tl(selected)
        if total_min * 60 > window_s:
            worst = min(selected, key=lambda c: c.get("_ratio", 0))
            worst["drop_reason"] = "removed to fit time window (real route exceeded it)"
            overflow.append(worst)
            selected = [s for s in selected if s is not worst]
            continue
        closed = next(((stop, t) for t, stop in zip(timeline, selected)
                       if not optimize.is_open_at(stop, t["_arrive_dt"])), None)
        if closed:
            stop, t = closed
            stop["drop_reason"] = "closed at arrival (%s)" % t["arrive"]
            closed_out.append(id(stop))
            overflow.append(stop)
            selected = [s for s in selected if s is not stop]
            continue
        break

    # Phase 2 — fill remaining slack: re-add the best value-per-time overflow
    # stops that still fit the real route + opening hours (the old loop only
    # ever dropped, leaving the window under-used). Highest ratio first.
    addable = [c for c in overflow if c.get("value", 0) > 0
               and id(c) not in closed_out]
    addable.sort(key=lambda c: c.get("_ratio", 0), reverse=True)
    changed = True
    while changed and len(selected) < 9:
        changed = False
        for c in list(addable):
            # cheap prefilter so we don't route obviously-too-big trials
            if total_min * 60 + c.get("_cost_s", 0) > window_s:
                continue
            trial = sorted(selected + [c], key=lambda x: x.get("progress", 0))
            r2, tl2, ad2, tot2, fl2 = tl(trial)
            if tot2 * 60 > window_s:
                continue
            if any(not optimize.is_open_at(st, t["_arrive_dt"])
                   for t, st in zip(tl2, trial)):
                continue
            selected, route, timeline, final_leg = trial, r2, tl2, fl2
            arrive_dest, total_min = ad2, tot2
            addable.remove(c)
            overflow = [o for o in overflow if o is not c]
            changed = True
            break

    if not selected:
        arrive_dest = _ceil_step(
            start + timedelta(seconds=int(round(base_s * (1 + pad_pct)))))
        total_min = round((arrive_dest - start).total_seconds() / 60)
        route, timeline = _base_route(origin, dest, mode), []
        final_leg = {
            "to": dest.get("formatted", "destination"),
            "drive_min": total_min,
            "drive_raw_min": round(base_s / 60),
            "drive_pad_min": total_min - round(base_s / 60),
        }

    for t in timeline:
        t.pop("_arrive_dt", None)

    # Localize the destination arrival into the destination's own clock.
    dest_arrive_local = arrive_dest + timedelta(seconds=dest_off - origin_off)
    buffer_min = round(window_s / 60) - total_min

    haz = hazards_mod.check(base, start.strftime("%Y-%m-%d"))

    # For driving routes, pin each stop to its real parking lot so navigation
    # ends in the lot, not a center-of-place pin. Best-effort: any failure just
    # leaves the place pin. Annotate the timeline so the plan surfaces the lot.
    if maps_url.MODE_PARAM.get(mode.lower(), "driving") == "driving":
        loc_to_parking = {}
        for stop in selected:
            pk = providers.find_parking(stop.get("name"), stop.get("lat"), stop.get("lng"))
            if pk:
                stop["parking"] = pk
                loc_to_parking["%s,%s" % (stop["lat"], stop["lng"])] = pk
        for t in timeline:
            pk = loc_to_parking.get(t.get("location"))
            if pk:
                t["parking"] = pk

    url = maps_url.build(origin, dest, selected, mode)

    plan = {
        "feasible": True,
        "origin": origin["formatted"],
        "destination": dest["formatted"],
        "mode": mode,
        "depart": _hm(start),
        "depart_tz": origin_zone,
        "arrive": _hm(dest_arrive_local),
        "arrive_tz": dest_zone,
        "window_min": round(window_s / 60),
        "trip_min": total_min,
        "buffer_min": buffer_min,
        "drive_pad_pct": round(pad_pct * 100),
        "drive_pad_total_min": sum(t.get("drive_pad_min", 0) for t in timeline)
                               + (final_leg or {}).get("drive_pad_min", 0),
        "num_stops": len(selected),
        "timezone": {"origin": origin_zone, "destination": dest_zone, "note": tz_note},
        "map_url": url,
        "timeline": timeline,
        "final_leg": final_leg,
        "overflow": [
            {"stop": c.get("name"), "rating": c.get("rating"),
             "reason": c.get("drop_reason", "did not fit")}
            for c in overflow
        ],
        "hazards": haz,
    }
    _write(args.out, plan)
    print(json.dumps({
        "feasible": True, "num_stops": len(selected), "trip_min": total_min,
        "arrive": _hm(dest_arrive_local), "arrive_tz": dest_zone,
        "buffer_min": buffer_min, "window_min": round(window_s / 60),
        "drive_pad_pct": round(pad_pct * 100),
        "drive_pad_total_min": plan["drive_pad_total_min"],
        "tz_note": tz_note, "map_url": url, "plan_file": args.out,
        "num_overflow": len(overflow),
        "road_events": len(haz.get("road_events", [])),
    }, indent=2))


def main():
    ap = argparse.ArgumentParser(prog="plan.py")
    sub = ap.add_subparsers(dest="cmd", required=True)

    d = sub.add_parser("discover")
    d.add_argument("--origin", required=True)
    d.add_argument("--destination", required=True)
    d.add_argument("--mode", default="driving")
    d.add_argument("--state", default=".trip_state/state.json")
    d.add_argument("--query", action="append", default=[],
                   help="search text for candidate stops; repeat it. Replaces "
                        "the default scenic queries, e.g. from the trip style.")
    d.set_defaults(func=cmd_discover)

    b = sub.add_parser("build")
    b.add_argument("--state", default=".trip_state/state.json")
    b.add_argument("--start", required=True)
    b.add_argument("--end", required=True)
    b.add_argument("--out", default=".trip_state/plan.json")
    b.add_argument("--drive-pad-pct", type=float, default=0.25,
                   help="fraction added to EVERY drive leg for roadwork + quick "
                        "roadside photo stops, baked into each timeline entry "
                        "(default 0.25 = 25%%; pass 0 to disable)")
    b.set_defaults(func=cmd_build)

    args = ap.parse_args()
    try:
        args.func(args)
    except providers.ProviderError as e:
        raise SystemExit("PROVIDER ERROR: %s" % e)


if __name__ == "__main__":
    main()
