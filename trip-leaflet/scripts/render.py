#!/usr/bin/env python3
"""Render a trip JSON file into one self-contained, phone-friendly HTML leaflet.

Usage:
  python3 render.py trip.json -o leaflet.html

Relative paths in the JSON (photos, hero SVG) resolve against the JSON file's
folder. Photos are embedded as data URIs, so the output is a single file.
The schema is in references/trip-schema.md. Standard library only.
"""
import argparse
import base64
import html
import json
import mimetypes
import os
import re
import sys
import urllib.parse

TRANSIT_MODES = {"bus", "train", "tram", "metro", "subway", "ferry", "coach", "transit", "cable car"}
MODE_LABEL = {"walk": "Walk", "walking": "Walk", "bus": "Bus", "train": "Train", "tram": "Tram",
              "metro": "Metro", "subway": "Subway", "ferry": "Ferry", "coach": "Coach",
              "drive": "Drive", "driving": "Drive", "taxi": "Taxi", "cycle": "Cycle",
              "cycling": "Cycle", "transit": "Transit", "cable car": "Cable car", "flight": "Flight"}
GMAPS_MODE = {"walk": "walking", "walking": "walking", "drive": "driving", "driving": "driving",
              "taxi": "driving", "cycle": "bicycling", "cycling": "bicycling"}

DEFAULT_COLORS = {
    "bg": "light-dark(#ffffff,#0b1d22)",
    "ink": "light-dark(#13262c,#e8f0ef)",
    "mute": "light-dark(#4d6268,#a9bcbe)",
    "primary": "#0d4f5c",
    "primary-text": "light-dark(#0d4f5c,#7fd1c7)",
    "soft": "light-dark(#e6f1f1,#12303a)",
    "accent": "light-dark(#8a5f00,#ffcc33)",
    "pin": "#ffcc33",
    "line": "light-dark(#d5e2e2,#23434c)",
    "card": "light-dark(#ffffff,#102a31)",
    "hero-ink": "#d9ecec",
}
SAFE_CSS = re.compile(r"^[#a-zA-Z0-9(),.%\s-]+$")
SAFE_FONT = re.compile(r"^[A-Za-z0-9 ]+$")

warnings = []

# Words the page shows around the content. A trip can change them in
# "labels" to suit its style; the defaults are plain.
LABELS = {
    "prep_title": "Before you go",
    "prep_intro": "Tick items off as you go. Ticks are saved on this device.",
    "nav_prep": None,  # defaults to prep_title
    "map_button": "Open in Google Maps",
    "left_out_title": "Left out this time",
    "nav_left_out": "Left out",
}
L = dict(LABELS)

# Rules that can hide content. Checked in a trip's own stylesheet.
HIDE_RE = re.compile(r"display\s*:\s*none|visibility\s*:\s*hidden|opacity\s*:\s*0(?![.\d])|font-size\s*:\s*0(?![.\d])", re.I)


def warn(msg):
    warnings.append(msg)


# ---------- text helpers ----------

def md(s):
    """Escape text, then allow **bold** and [label](https://url) only."""
    s = html.escape(s or "", quote=True)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)

    def link(m):
        label, url = m.group(1), html.unescape(m.group(2))
        if not re.match(r"^(https?:|tel:|mailto:)", url):
            return m.group(0)
        return '<a href="%s">%s</a>' % (html.escape(url, quote=True), label)
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, s)


def esc(s):
    return html.escape(s or "", quote=True)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-") or "x"


# ---------- maps URLs ----------

def search_url(query, place_id=None):
    p = {"api": "1", "query": query}
    if place_id:
        p["query_place_id"] = place_id
    return "https://www.google.com/maps/search/?" + urllib.parse.urlencode(p, quote_via=urllib.parse.quote)


def clean_maps_url(u):
    # googleMapsUri carries a tracking suffix (&g_mp=...); drop it, keep the full URL.
    return u.split("&g_mp")[0] if u else u


class Places:
    def __init__(self, places):
        self.p = places or {}

    def get(self, pid):
        if pid not in self.p:
            warn("unknown place id: %s" % pid)
        return self.p.get(pid, {"name": pid})

    def label(self, ref):
        """Text Google Maps can route to: a place id becomes 'Name, address'."""
        if isinstance(ref, dict):
            if "place" in ref:
                return self.label(ref["place"])
            if "lat" in ref and "lng" in ref:
                return "%s,%s" % (ref["lat"], ref["lng"])
            return ref.get("query") or ref.get("label", "")
        if ref in self.p:
            pl = self.p[ref]
            if pl.get("address"):
                return "%s, %s" % (pl.get("name", ref), pl["address"])
            return pl.get("query") or pl.get("name", ref)
        return ref

    def url(self, ref):
        """Best single-place URL for a place id or a pin dict."""
        if isinstance(ref, dict):
            if ref.get("maps_url"):
                return clean_maps_url(ref["maps_url"])
            if "place" in ref:
                return self.url(ref["place"])
            if "lat" in ref and "lng" in ref:
                return search_url("%s,%s" % (ref["lat"], ref["lng"]))
            return search_url(ref.get("query") or ref.get("label", ""), ref.get("place_id"))
        pl = self.get(ref)
        if pl.get("maps_url"):
            return clean_maps_url(pl["maps_url"])
        return search_url(self.label(ref), pl.get("place_id"))


def dir_url(places, origin, destination, mode="walking", waypoints=None):
    q = {"api": "1", "origin": places.label(origin), "destination": places.label(destination),
         "travelmode": GMAPS_MODE.get(mode, "transit" if mode in TRANSIT_MODES else mode)}
    if waypoints:
        if len(waypoints) > 9:
            warn("map with more than 9 waypoints will be cut by Google Maps: %s" % places.label(origin))
        q["waypoints"] = "|".join(places.label(w) for w in waypoints)
    return "https://www.google.com/maps/dir/?" + urllib.parse.urlencode(q, quote_via=urllib.parse.quote)


# ---------- files ----------

def data_uri(path):
    mime = mimetypes.guess_type(path)[0] or "image/jpeg"
    with open(path, "rb") as f:
        return "data:%s;base64,%s" % (mime, base64.b64encode(f.read()).decode())


# ---------- sections ----------

def render_stop(item, places, base):
    pl = places.get(item["place"]) if item.get("place") else {}
    title = item.get("title") or pl.get("name", "")
    fig = ""
    photo = item.get("photo") or pl.get("photo")
    if photo:
        path = os.path.join(base, photo)
        if os.path.exists(path):
            credit = item.get("photo_credit") or pl.get("photo_credit") or ""
            cap = "<figcaption>%s</figcaption>" % esc(credit) if credit else ""
            fig = '<figure><img src="%s" alt="%s" loading="lazy">%s</figure>' % (data_uri(path), esc(title), cap)
        else:
            warn("photo file missing for %s: %s" % (title, path))
    else:
        warn("no photo for stop: %s" % title)
    body = "".join("<p>%s</p>" % md(p) for p in item.get("body", []))
    facts = "".join("<div><dt>%s</dt><dd>%s</dd></div>" % (esc(k), md(v)) for k, v in item.get("facts", []))
    btns = []
    if item.get("place") or item.get("maps_url"):
        u = clean_maps_url(item["maps_url"]) if item.get("maps_url") else places.url(item["place"])
        btns.append('<a class="btn" href="%s">%s</a>' % (esc(u), esc(L["map_button"])))
    for l in item.get("links", []):
        btns.append('<a class="btn alt" href="%s">%s</a>' % (esc(l["url"]), esc(l["label"])))
    end = '<span class="e">to %s</span>' % esc(item["end"]) if item.get("end") else ""
    return f"""
<li class="stop" data-place="{esc(item.get('place', ''))}">
  <div class="when"><span class="t">{esc(item.get('start', ''))}</span>{end}</div>
  <div class="card">
    {fig}
    <div class="txt">
      {'<p class="kind">%s</p>' % esc(item['kind']) if item.get('kind') else ''}
      <h3>{esc(title)}</h3>
      {body}
      {'<dl>' + facts + '</dl>' if facts else ''}
      <div class="btns">{''.join(btns)}</div>
    </div>
  </div>
</li>"""


def render_leg(item, places):
    mode = (item.get("mode") or "").lower()
    chip = '<span class="mode">%s</span> ' % esc(MODE_LABEL.get(mode, mode.title())) if mode else ""
    pins = []
    for p in item.get("pins", []):
        label = p.get("label") or (places.get(p["place"]).get("name") if p.get("place") else p.get("query", ""))
        pins.append('<a class="pin" href="%s">%s</a>' % (esc(places.url(p)), esc(label)))
    d = item.get("directions")
    if d:
        u = dir_url(places, d["from"], d["to"], d.get("mode", mode or "walking"), d.get("waypoints"))
        pins.append('<a class="pin route" href="%s">%s</a>' % (esc(u), esc(d.get("label", "Directions"))))
    if mode in TRANSIT_MODES and not item.get("pins"):
        warn("transit leg at %s has no pins for its stops or stations" % item.get("time", "?"))
    pin_html = '<span class="pins">%s</span>' % "".join(pins) if pins else ""
    return f'<li class="leg" data-mode="{esc(mode)}"><span class="t">{esc(item.get("time", ""))}</span><div><p>{chip}{md(item.get("text", ""))}</p>{pin_html}</div></li>'


def render_day(day, places, base):
    maps = []
    for m in day.get("maps", []):
        u = m.get("url") or dir_url(places, m["origin"], m["destination"], m.get("mode", "walking"), m.get("waypoints"))
        maps.append('<a href="%s">%s</a>' % (esc(u), esc(m["label"])))
    items = "\n".join(render_stop(i, places, base) if i["type"] == "stop" else render_leg(i, places)
                      for i in day.get("items", []))
    sub = "<p class=\"daysub\">%s</p>" % md(day["subtitle"]) if day.get("subtitle") else ""
    return f"""
<section id="{esc(day['id'])}">
  <div class="dayhead"><h2>{esc(day['title'])}</h2><p>{' · '.join(maps)}</p></div>
  {sub}
  <ol>{items}</ol>
</section>"""


def render_prep(prep, key):
    if not prep:
        warn("no 'prep' list: add the before-you-go to-do items")
        return ""
    groups = []
    for gi, g in enumerate(prep):
        lis = []
        for ii, it in enumerate(g.get("items", [])):
            cid = "c%d-%d" % (gi, ii)
            link = it.get("link")
            if isinstance(link, str):
                link = {"label": "Open", "url": link}
            la = ' <a href="%s">%s</a>' % (esc(link["url"]), esc(link["label"])) if link else ""
            when = '<span class="due">%s</span>' % esc(it["when"]) if it.get("when") else ""
            lis.append(f'<li><input type="checkbox" id="{cid}"><label for="{cid}">{md(it["text"])}{la}{when}</label></li>')
        groups.append('<div class="box"><h3>%s</h3><ul class="todo">%s</ul></div>' % (esc(g["group"]), "".join(lis)))
    return f"""
<section id="prep">
  <div class="dayhead"><h2>{esc(L["prep_title"])}</h2><p>{md(L["prep_intro"])}</p></div>
  <div class="cols">{''.join(groups)}</div>
</section>
<script>
(function(){{var k={json.dumps('trip-leaflet:' + key)};var s={{}};try{{s=JSON.parse(localStorage.getItem(k)||'{{}}')}}catch(e){{}}
document.querySelectorAll('.todo input').forEach(function(c){{c.checked=!!s[c.id];c.addEventListener('change',function(){{s[c.id]=c.checked;try{{localStorage.setItem(k,JSON.stringify(s))}}catch(e){{}}}})}})}})();
</script>"""


def render_notes(trip):
    boxes = []
    for n in trip.get("notes", []):
        lis = "".join("<li>%s</li>" % md(x) for x in n.get("items", []))
        boxes.append('<div class="box" id="%s"><h3>%s</h3><ul>%s</ul></div>' % (esc(n.get("id", slug(n["title"]))), esc(n["title"]), lis))
    if trip.get("left_out"):
        lis = "".join("<li><b>%s</b>: %s</li>" % (esc(x["name"]), md(x["why"])) for x in trip["left_out"])
        boxes.append('<div class="box" id="left-out"><h3>%s</h3><ul>%s</ul></div>' % (esc(L["left_out_title"]), lis))
    if not boxes:
        return ""
    return '<section id="notes"><div class="cols">%s</div></section>' % "".join(boxes)


def render_hero(trip, places, base):
    h = trip.get("hero", {})
    if h.get("svg_file"):
        with open(os.path.join(base, h["svg_file"])) as f:
            svg = f.read()
        svg = re.sub(r"<\?xml[^>]*\?>", "", svg)
        svg = re.sub(r"<script.*?</script>", "", svg, flags=re.S | re.I)  # keep the page script-free apart from the checklist
        svg = svg.replace("<svg", '<svg class="sky" role="img" aria-label="%s"' % esc(h.get("alt", trip["title"])), 1)
        return svg
    img = h.get("image") or (places.get(h["place"]).get("photo") if h.get("place") else None)
    if img:
        return '<img class="sky photo" src="%s" alt="%s">' % (data_uri(os.path.join(base, img)), esc(h.get("alt", "")))
    return ""


def theme_css(theme):
    colors = dict(DEFAULT_COLORS)
    for k, v in (theme.get("colors") or {}).items():
        if k in colors and SAFE_CSS.match(v):
            colors[k] = v
        else:
            warn("ignored theme colour %s=%s" % (k, v))
    return ";".join("--%s:%s" % kv for kv in colors.items())


def fonts(theme):
    hf = theme.get("heading_font", "Zilla Slab")
    bf = theme.get("body_font", "Source Sans 3")
    for f in (hf, bf):
        if not SAFE_FONT.match(f):
            raise SystemExit("font names may hold letters, digits and spaces only: %r" % f)
    link = ""
    if theme.get("google_fonts", True):
        fam = "family=%s:wght@600;700&family=%s:ital,wght@0,400;0,600;0,700;1,400" % (hf.replace(" ", "+"), bf.replace(" ", "+"))
        link = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
                '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
                '<link href="https://fonts.googleapis.com/css2?%s&display=swap" rel="stylesheet">' % fam)
    return hf, bf, link


# CORE is always included: colour and font variables, no sideways scroll,
# focus rings, the to-do tick, and reduced motion. A trip's own stylesheet
# cannot remove these.
CORE_CSS = """
:root{color-scheme:light dark;%(vars)s;--heading-font:"%(hf)s",Georgia,serif;--body-font:"%(bf)s",system-ui,sans-serif}
*{box-sizing:border-box;min-width:0}
html{scroll-padding-top:64px}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.55 var(--body-font);overflow-x:clip}
img,svg{max-width:100%%}
a{color:inherit}
a:focus-visible,input:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
.todo input:checked+label{text-decoration:line-through}
@media(prefers-reduced-motion:no-preference){.lamp{animation:glow 3s ease-in-out infinite alternate}}
@keyframes glow{from{opacity:.55}to{opacity:1}}
@media print{nav{display:none}}
"""

# LOOK is the default design. A trip's stylesheet is added after it
# ("extend"), or replaces it ("replace").
LOOK_CSS = """
h1,h2,h3{font-family:var(--heading-font);line-height:1.05;letter-spacing:-.01em;text-wrap:balance;margin:0}
.hero{background:var(--primary);color:#fff}
.sky{display:block;width:100%%;height:clamp(210px,42vw,380px)}
.sky.photo{object-fit:cover}
.head{padding:20px max(5vw,16px) 28px;max-width:980px;margin:0 auto}
.head h1{font-size:clamp(40px,8vw,64px)}
.head .sub{font-size:19px;margin:10px 0 0;color:var(--hero-ink)}
.intro{max-width:980px;margin:0 auto;padding:28px max(5vw,16px) 8px}
.intro p{margin:0 0 14px;max-width:64ch}
.keys{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%%,200px),1fr));gap:10px;margin:18px 0 6px;padding:0;list-style:none}
.keys li{background:var(--soft);border-radius:12px;padding:12px 14px}
.keys b{display:block;font-family:var(--heading-font);font-size:21px}
.keys span{color:var(--mute);font-size:15px}
nav{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line)}
nav div{max-width:980px;margin:0 auto;display:flex;gap:6px;overflow-x:auto;padding:8px max(5vw,16px)}
nav a{flex:none;text-decoration:none;font-weight:600;font-size:15px;padding:10px 14px;border-radius:999px;background:var(--soft)}
section{max-width:980px;margin:0 auto;padding:30px max(5vw,16px) 10px}
.dayhead{display:flex;flex-wrap:wrap;align-items:end;justify-content:space-between;gap:8px 16px;border-bottom:3px solid var(--primary);padding-bottom:10px;margin-bottom:8px}
.dayhead h2{font-size:clamp(32px,6vw,44px)}
.dayhead p,.daysub{margin:0;color:var(--mute)}
.dayhead a{font-weight:600}
ol{list-style:none;margin:0;padding:0}
.leg,.stop{display:grid;grid-template-columns:76px minmax(0,1fr);gap:14px;padding:12px 0}
.t{font-family:var(--heading-font);font-weight:700;font-size:24px;color:var(--accent);white-space:nowrap;font-variant-numeric:tabular-nums}
.leg .t{font-size:18px;color:var(--mute)}
.leg>div{border-left:2px dashed var(--line);padding-left:12px}
.leg p{margin:0;color:var(--mute)}
.leg b{color:var(--ink)}
.mode{display:inline-block;font-size:13px;font-weight:700;text-transform:uppercase;letter-spacing:.04em;color:var(--primary-text);border:1px solid currentColor;border-radius:6px;padding:0 6px;margin-right:4px;vertical-align:1px}
.pins{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.pin{display:inline-flex;align-items:center;min-height:36px;padding:0 12px;border-radius:999px;border:1px solid var(--line);background:var(--card);font-size:15px;font-weight:600;text-decoration:none}
.pin::before{content:"";width:9px;height:9px;border-radius:50%% 50%% 50%% 0;transform:rotate(-45deg);background:var(--pin);margin-right:8px;flex:none}
.pin.route::before{border-radius:2px;transform:none;width:10px;height:3px}
.when{display:flex;flex-direction:column}
.when .e{color:var(--mute);font-size:14px;white-space:nowrap}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;overflow:hidden}
figure{margin:0;position:relative}
figure img{display:block;width:100%%;aspect-ratio:16/9;object-fit:cover}
figcaption{position:absolute;right:8px;bottom:8px;background:#000a;color:#fff;font-size:13px;padding:2px 8px;border-radius:6px;max-width:90%%}
.txt{padding:16px 18px 18px}
.kind{margin:0 0 4px;color:var(--primary-text);font-weight:700;font-size:15px}
.txt h3{font-size:clamp(25px,4.6vw,32px);margin-bottom:8px}
.txt p{margin:0 0 10px}
dl{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 14px}
dl div{background:var(--soft);border-radius:8px;padding:6px 10px;font-size:15px}
dt{display:inline;font-weight:700}
dt::after{content:": "}
dd{display:inline;margin:0}
.btns{display:flex;flex-wrap:wrap;gap:8px}
.btn{display:inline-flex;align-items:center;min-height:44px;padding:0 18px;border-radius:999px;background:var(--primary);color:#fff;text-decoration:none;font-weight:700}
.btn::before{content:"";width:12px;height:12px;border-radius:50%% 50%% 50%% 0;transform:rotate(-45deg);background:var(--pin);margin-right:10px}
.btn.alt{background:var(--soft);color:var(--ink)}
.btn.alt::before{display:none}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%%,280px),1fr));gap:16px;margin-top:12px}
.box{background:var(--soft);border-radius:16px;padding:18px 20px}
.box h3{font-size:24px;margin-bottom:8px}
.box ul{margin:0;padding-left:20px}
.box li{margin:0 0 8px}
.todo{list-style:none;padding:0!important}
.todo li{display:flex;gap:10px;align-items:flex-start}
.todo input{flex:none;width:22px;height:22px;margin:2px 0 0;accent-color:var(--primary)}
.todo label{cursor:pointer}
.todo input:checked+label{text-decoration:line-through;color:var(--mute)}
.due{display:inline-block;margin-left:6px;font-size:13px;font-weight:700;color:var(--primary-text);background:var(--card);border-radius:6px;padding:0 6px}
footer{max-width:980px;margin:24px auto 0;padding:20px max(5vw,16px) 40px;color:var(--mute);font-size:14px;border-top:1px solid var(--line)}
@media(max-width:600px){body{font-size:16px}.leg,.stop{grid-template-columns:58px minmax(0,1fr);gap:10px}.t{font-size:20px}.leg .t{font-size:16px}.txt{padding:14px}}
@media print{.card,.box{break-inside:avoid}}
"""


def style_css(theme, base):
    """The default look, the trip's own stylesheet, or both."""
    mode = theme.get("style_mode", "extend")
    if mode not in ("extend", "replace"):
        raise SystemExit('theme.style_mode must be "extend" or "replace", not %r' % mode)
    look = LOOK_CSS % {}
    if not theme.get("style_file"):
        if mode == "replace":
            warn('style_mode is "replace" but there is no style_file; using the default look')
        return look
    with open(os.path.join(base, theme["style_file"])) as f:
        custom = f.read()
    custom = re.sub(r"</style", r"<\\/style", custom, flags=re.I)  # cannot close the <style> element
    screen = re.sub(r"@media\s+print\s*\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}", "", custom, flags=re.I)
    if HIDE_RE.search(screen):
        warn("the style file hides something (display:none, visibility:hidden, opacity:0 or font-size:0). "
             "Check that it hides only decoration, never times, pins, buttons, prep items or credits")
    if re.search(r"@import|url\(\s*['\"]?https?:", custom, re.I):
        warn("the style file loads something from the web; the page will not work fully offline")
    return (look if mode == "extend" else "") + "\n/* trip style: %s */\n" % os.path.basename(theme["style_file"]).replace("*/", "") + custom


def render(trip, base):
    places = Places(trip.get("places"))
    theme = trip.get("theme", {})
    for k, v in (trip.get("labels") or {}).items():
        if k not in LABELS:
            warn("ignored unknown label %r" % k)
        elif isinstance(v, str) and v.strip():
            L[k] = v
    if "map" not in L["map_button"].lower():
        warn('labels.map_button %r does not say "map"; the reader may not see that it opens a map' % L["map_button"])
    hf, bf, font_link = fonts(theme)
    css = CORE_CSS % {"vars": theme_css(theme), "hf": hf, "bf": bf} + style_css(theme, base)
    intro = "".join("<p>%s</p>" % md(p) for p in trip.get("intro", []))
    keys = "".join("<li><b>%s</b><span>%s</span></li>" % (esc(k["label"]), md(k["text"])) for k in trip.get("key_facts", []))
    prep = render_prep(trip.get("prep"), trip["title"])
    days = "".join(render_day(d, places, base) for d in trip.get("days", []))
    notes = render_notes(trip)
    nav = []
    if trip.get("prep"):
        nav.append('<a href="#prep">%s</a>' % esc(L["nav_prep"] or L["prep_title"]))
    nav += ['<a href="#%s">%s</a>' % (esc(d["id"]), esc(d.get("nav", d["title"]))) for d in trip.get("days", [])]
    nav += ['<a href="#%s">%s</a>' % (esc(n.get("id", slug(n["title"]))), esc(n.get("nav", n["title"]))) for n in trip.get("notes", [])]
    if trip.get("left_out"):
        nav.append('<a href="#left-out">%s</a>' % esc(L["nav_left_out"]))
    footer = "".join("<p>%s</p>" % md(p) for p in ([trip["footer"]] if isinstance(trip.get("footer"), str) else trip.get("footer", [])))
    return f"""<!DOCTYPE html>
<html lang="{esc(trip.get('lang', 'en'))}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(trip['title'])}</title>
{font_link}
<style>{css}</style>
</head>
<body data-style="{esc(slug(theme.get('style', 'default')))}">
<header class="hero">
{render_hero(trip, places, base)}
<div class="head">
  <h1>{esc(trip['title'])}</h1>
  {'<p class="sub">%s</p>' % md(trip['subtitle']) if trip.get('subtitle') else ''}
</div>
</header>
<div class="intro">
  {intro}
  {'<ul class="keys">%s</ul>' % keys if keys else ''}
</div>
<nav aria-label="Sections"><div>{''.join(nav)}</div></nav>
{prep}
{days}
{notes}
<footer>{footer}</footer>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trip", help="trip JSON file")
    ap.add_argument("-o", "--out", required=True, help="output HTML file")
    a = ap.parse_args()
    with open(a.trip) as f:
        trip = json.load(f)
    page = render(trip, os.path.dirname(os.path.abspath(a.trip)))
    with open(a.out, "w") as f:
        f.write(page)
    kb = len(page.encode()) // 1024
    print("wrote %s (%d KB)" % (a.out, kb))
    if kb > 4096:
        warn("file is over 4 MB; re-fetch photos with a smaller --width")
    for w in warnings:
        print("WARNING:", w, file=sys.stderr)


if __name__ == "__main__":
    main()
