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


def encode_polyline(points):
    """Encode a list of (lat, lng) as a Google encoded polyline."""
    out, prev_lat, prev_lng = [], 0, 0
    for lat, lng in points:
        ilat, ilng = int(round(lat * 1e5)), int(round(lng * 1e5))
        for d in (ilat - prev_lat, ilng - prev_lng):
            v = ~(d << 1) if d < 0 else (d << 1)
            while v >= 0x20:
                out.append(chr((0x20 | (v & 0x1F)) + 63))
                v >>= 5
            out.append(chr(v + 63))
        prev_lat, prev_lng = ilat, ilng
    return "".join(out)


def bearing_deg(a, b):
    """Initial compass bearing (0..360) from (lat,lng) a to (lat,lng) b."""
    lat1, lat2 = math.radians(a[0]), math.radians(b[0])
    dlng = math.radians(b[1] - a[1])
    x = math.sin(dlng) * math.cos(lat2)
    y = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(dlng)
    return (math.degrees(math.atan2(x, y)) + 360.0) % 360.0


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
    """0..1 position of nearest polyline vertex to point p (for ordering stops).

    A round trip has no path to measure along: its base route is the single
    start point. There, order stops by compass bearing from the start, so the
    day sweeps round in one loop instead of zig-zagging.
    """
    if not points:
        return 0.0
    cum = cumulative_km(points)
    if cum[-1] == 0:
        return bearing_deg(points[0], (p["lat"], p["lng"])) / 360.0
    total = cum[-1]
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
