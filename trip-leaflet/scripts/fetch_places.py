#!/usr/bin/env python3
"""Fill in Google Maps details and photos for a trip JSON file.

Usage:
  python3 fetch_places.py trip.json [--photos-dir photos] [--width 800] [--refresh]

For each entry in "places" that has a "query", this script fills in:
  name (if missing), address, place_id, maps_url, lat, lng
  photo + photo_credit (unless the entry sets "photo": false or already has a photo)
For each leg pin that has a "query" and no "maps_url", it fills in maps_url,
place_id, lat, lng and "resolved" (the name Google matched, so you can check it).

The trip JSON is updated in place. Check the printed matches: text search can
match the wrong bus stop or a same-named place in another city.
Needs GOOGLE_MAPS_API_KEY (Places API (New) enabled). Standard library only.
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

SEARCH_URL = "https://places.googleapis.com/v1/places:searchText"
FIELDS = "places.id,places.displayName,places.formattedAddress,places.googleMapsUri,places.location,places.photos"


def key():
    k = os.environ.get("GOOGLE_MAPS_API_KEY")
    if not k:
        sys.exit("GOOGLE_MAPS_API_KEY is not set. Enable Places API (New) on the key and export it.")
    return k


def _open(req, timeout):
    """urlopen with 3 tries, for flaky networks."""
    for attempt in range(3):
        try:
            return urllib.request.urlopen(req, timeout=timeout)
        except urllib.error.HTTPError:
            raise
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt == 2:
                raise
            print("  network error (%s), retrying" % e, file=sys.stderr)
            time.sleep(2 * (attempt + 1))


_cache = {}


def search(query, bias=None):
    if query in _cache:
        return _cache[query]
    body = {"textQuery": query, "maxResultCount": 1}
    if bias:
        body["locationBias"] = {"circle": {"center": {"latitude": bias[0], "longitude": bias[1]}, "radius": 20000.0}}
    req = urllib.request.Request(SEARCH_URL, data=json.dumps(body).encode(), method="POST", headers={
        "Content-Type": "application/json", "X-Goog-Api-Key": key(), "X-Goog-FieldMask": FIELDS})
    try:
        with _open(req, 30) as r:
            res = json.load(r).get("places", [])
    except urllib.error.HTTPError as e:
        sys.exit("Places search failed for %r: %s %s" % (query, e.code, e.read()[:300]))
    except (urllib.error.URLError, TimeoutError) as e:
        print("  network failed for %r: %s" % (query, e), file=sys.stderr)
        return "NETWORK"
    _cache[query] = res[0] if res else None
    return _cache[query]


def download_photo(photo, path, width):
    url = "https://places.googleapis.com/v1/%s/media?%s" % (
        photo["name"], urllib.parse.urlencode({"maxWidthPx": width, "key": key()}))
    with _open(url, 60) as r, open(path, "wb") as f:
        f.write(r.read())
    by = ", ".join(a.get("displayName", "") for a in photo.get("authorAttributions", []) if a.get("displayName"))
    return "Photo: %s, via Google Maps" % (by or "Google Maps contributor")


def fill(entry, hit):
    entry.setdefault("name", hit.get("displayName", {}).get("text", ""))
    entry["address"] = hit.get("formattedAddress", "")
    entry["place_id"] = hit.get("id", "")
    entry["maps_url"] = (hit.get("googleMapsUri") or "").split("&g_mp")[0]
    loc = hit.get("location") or {}
    entry["lat"], entry["lng"] = loc.get("latitude"), loc.get("longitude")
    entry["resolved"] = "%s, %s" % (hit.get("displayName", {}).get("text", ""), entry["address"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trip")
    ap.add_argument("--photos-dir", default="photos", help="folder for photos, relative to the trip JSON")
    ap.add_argument("--width", type=int, default=800, help="photo width in px (default 800)")
    ap.add_argument("--refresh", action="store_true", help="look up entries that already have a maps_url")
    a = ap.parse_args()

    base = os.path.dirname(os.path.abspath(a.trip))
    with open(a.trip) as f:
        trip = json.load(f)
    os.makedirs(os.path.join(base, a.photos_dir), exist_ok=True)
    bias = None
    if trip.get("area_center"):
        bias = (trip["area_center"]["lat"], trip["area_center"]["lng"])

    print("PLACES")
    for pid, entry in trip.get("places", {}).items():
        if not entry.get("query") or (entry.get("maps_url") and not a.refresh):
            continue
        hit = search(entry["query"], bias)
        if hit == "NETWORK":
            print("  %-14s NETWORK ERROR, run again to retry" % pid)
            continue
        if not hit:
            print("  %-14s NO MATCH for %r" % (pid, entry["query"]))
            continue
        fill(entry, hit)
        got_photo = ""
        if entry.get("photo") is not False and not entry.get("photo") and hit.get("photos"):
            rel = os.path.join(a.photos_dir, "%s.jpg" % pid)
            entry["photo_credit"] = download_photo(hit["photos"][0], os.path.join(base, rel), a.width)
            entry["photo"] = rel
            got_photo = " + photo"
        print("  %-14s -> %s%s" % (pid, entry["resolved"], got_photo))

    print("PINS")
    for day in trip.get("days", []):
        for item in day.get("items", []):
            for pin in item.get("pins", []):
                if not pin.get("query") or (pin.get("maps_url") and not a.refresh):
                    continue
                hit = search(pin["query"], bias)
                if hit == "NETWORK":
                    print("  %s NETWORK ERROR for %r, run again to retry" % (item.get("time", "?"), pin["query"]))
                    continue
                if not hit:
                    print("  %s NO MATCH for %r (the page will fall back to a search link)" % (item.get("time", "?"), pin["query"]))
                    continue
                fill(pin, hit)
                pin.pop("name", None)
                print("  %s %-28s -> %s" % (item.get("time", "?"), pin.get("label", ""), pin["resolved"]))

    with open(a.trip, "w") as f:
        json.dump(trip, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("updated", a.trip)


if __name__ == "__main__":
    main()
