"""Geometry helpers: polyline decode, haversine, corridor sampling, progress."""
import math


def decode_polyline(s):
    """Decode a Google encoded polyline to a list of (lat, lng)."""
    if not s:
        return []
    coords, index, lat, lng = [], 0, 0, 0
    while index < len(s):
        for is_lng in (False, True):
            shift, result = 0, 0
            while True:
                b = ord(s[index]) - 63
                index += 1
                result |= (b & 0x1F) << shift
                shift += 5
                if b < 0x20:
                    break
            d = ~(result >> 1) if (result & 1) else (result >> 1)
            if is_lng:
                lng += d
            else:
                lat += d
        coords.append((lat / 1e5, lng / 1e5))
    return coords


def haversine_km(a, b):
    """Great-circle distance in km between (lat,lng) tuples."""
    r = 6371.0
    lat1, lng1 = math.radians(a[0]), math.radians(a[1])
    lat2, lng2 = math.radians(b[0]), math.radians(b[1])
    dlat, dlng = lat2 - lat1, lng2 - lng1
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlng / 2) ** 2
    return 2 * r * math.asin(min(1.0, math.sqrt(h)))


def sample_corridor(points, every_km=40.0):
    """Pick anchor points spaced ~every_km along a decoded polyline."""
    if not points:
        return []
    anchors = [points[0]]
    acc = 0.0
    for i in range(1, len(points)):
        acc += haversine_km(points[i - 1], points[i])
        if acc >= every_km:
            anchors.append(points[i])
            acc = 0.0
    if anchors[-1] != points[-1]:
        anchors.append(points[-1])
    return anchors


def cumulative_km(points):
    out = [0.0]
    for i in range(1, len(points)):
        out.append(out[-1] + haversine_km(points[i - 1], points[i]))
    return out


def progress_fraction(points, p):
    """0..1 position of nearest polyline vertex to point p (for ordering stops)."""
    if not points:
        return 0.0
    cum = cumulative_km(points)
    total = cum[-1] or 1.0
    best_i, best_d = 0, float("inf")
    for i, pt in enumerate(points):
        d = haversine_km(pt, (p["lat"], p["lng"]))
        if d < best_d:
            best_d, best_i = d, i
    return cum[best_i] / total


def min_dist_to_path_km(points, p):
    """Shortest distance (km) from point p to any polyline vertex (detour proxy)."""
    if not points:
        return 0.0
    return min(haversine_km(pt, (p["lat"], p["lng"])) for pt in points)
