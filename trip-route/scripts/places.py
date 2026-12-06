"""Scenic candidate discovery + per-place research (M1)."""
import providers
import geo

# Search queries run at each corridor anchor. Tuned for scenic value.
SCENIC_QUERIES = [
    "scenic viewpoint",
    "lookout",
    "waterfall",
    "lake",
    "national park",
    "provincial park",
    "hiking trail",
    "natural landmark",
]

# Default dwell time (minutes) by place type keyword, longest match wins.
DWELL_MIN = {
    "national_park": 120,
    "park": 45,
    "hiking_area": 90,
    "trail": 90,
    "waterfall": 30,
    "natural_feature": 30,
    "tourist_attraction": 45,
    "viewpoint": 15,
    "lookout": 15,
    "lake": 40,
    "museum": 60,
}
DEFAULT_DWELL_MIN = 30


def estimate_dwell_min(place):
    name = (place.get("name") or "").lower()
    types = [t.lower() for t in place.get("types", [])]
    hay = " ".join(types) + " " + name
    best = None
    for key, mins in DWELL_MIN.items():
        if key.replace("_", " ") in hay or key in hay:
            if best is None or mins > best:
                best = mins
    return best or DEFAULT_DWELL_MIN


def discover(base_route, corridor_every_km=40.0, search_radius_m=25000,
             per_query=5, max_candidates=40, queries=None):
    """Find scenic candidates along the route corridor. Deduped by place id."""
    pts = geo.decode_polyline(base_route["polyline"])
    anchors = geo.sample_corridor(pts, every_km=corridor_every_km)
    seen = {}
    for a in anchors:
        for q in (queries or SCENIC_QUERIES):
            try:
                found = providers.search_text(
                    q, lat=a[0], lng=a[1], radius_m=search_radius_m,
                    max_results=per_query,
                )
            except providers.ProviderError:
                continue
            for p in found:
                if not p.get("id") or p.get("lat") is None:
                    continue
                if p["id"] in seen:
                    continue
                p["dwell_min"] = estimate_dwell_min(p)
                p["detour_km"] = round(geo.min_dist_to_path_km(pts, p), 2)
                p["progress"] = round(geo.progress_fraction(pts, p), 4)
                seen[p["id"]] = p
    cands = list(seen.values())
    # Pre-trim by a cheap signal so we don't ship a huge list downstream.
    cands.sort(
        key=lambda c: ((c.get("rating") or 0) * (1 + (c.get("reviews") or 0)) ** 0.5),
        reverse=True,
    )
    return cands[:max_candidates]
