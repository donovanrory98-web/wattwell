"""Draws the council maps for Wattwell from data/official/bus_councils.csv. Run by hand when new figures come out:
    pip install --break-system-packages pillow numpy opencv-python-headless cairocffi pyproj
    python3 tools/maps.py
Every shade is grants paid divided by homes, straight from the official table. Boundaries are the ONS's."""
import csv, json, math, os, re, sys
from multiprocessing import Pool
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SITE = os.path.join(ROOT, "site")
sys.path.insert(0, os.path.join(ROOT, "tools", "carto"))
from carto import *

ST = {"sea": "#E4EAF2", "shore": [], "ramp": [(0, "#FFFFFF"), (1000, "#FFFFFF")], "relief": .0, "shadow": "#888888", "glow": 0, "coast": None, "river": "#B9C6D6", "edge": "#13203A", "wash": "#F3F5F8",
      "paper": "#FFFFFF", "halo": "#FFFFFF", "town": "#13203A", "town2": "#5B667C", "ink": "#13203A", "sub": "#45506A", "title": "#13203A", "pin": "#13203A", "pinline": "#FFFFFF", "rail": "#45506A",
      "f_town": ("schib-700", "schib-600"), "f_pin": "schib-700", "f_num": "schib-800", "f_title": "schib-800", "f_sub": "schib-500"}
CRED = "wattwell.co.uk. Figures: DESNZ. Boundaries: ONS and OS © Crown copyright 2026"
BINS = [(0, 1, "#FFF9E8"), (1, 2, "#FFEDBF"), (2, 4, "#FFD873"), (4, 6, "#F5B21A"), (6, 9, "#C98608"), (9, 12, "#8A5606"), (12, 99, "#4A2B07")]
shade = lambda v: next(c for a, b, c in BINS if a <= v < b)
NEWCODE = {"E08000038": "E08000016", "E08000039": "E08000019"}   # Barnsley and Sheffield were re-coded after the boundary file came out
SHORT = {"Bristol, City of": "Bristol", "Kingston upon Hull, City of": "Hull", "Herefordshire, County of": "Herefordshire", "Bournemouth, Christchurch and Poole": "Bournemouth and Poole", "King's Lynn and West Norfolk": "West Norfolk"}


def rows():
    lad = Data.get("lad"); out = []
    for r in csv.DictReader(open(os.path.join(ROOT, "data/official/bus_councils.csv"), encoding="utf-8")):
        g = lad[NEWCODE.get(r["code"], r["code"])][1]; big = max(g, key=lambda q: abs(area(q)))
        out.append({"n": SHORT.get(r["name"], r["name"]), "reg": r["region"], "v": float(r["bus_total_to_sep26"]) / float(r["households21"]) * 1000, "tot": int(r["bus_total_to_sep26"]), "g": g, "c": centre(big), "a": abs(area(big))})
    return out


def area(r): return sum(r[i][0] * r[i + 1][1] - r[i + 1][0] * r[i][1] for i in range(len(r) - 1)) / 2


def centre(r):
    """A point well inside the shape, for the label."""
    x0, y0, x1, y1 = poly_bbox([r]); best = None; n = 14
    seg = [(r[i], r[(i + 1) % len(r)]) for i in range(0, len(r), max(1, len(r) // 160))]
    for i in range(1, n):
        for j in range(1, n):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n
            if inside(x, y, [r]):
                d = min((x - a[0]) ** 2 + (y - a[1]) ** 2 for a, _ in seg)
                if best is None or d > best[0]: best = (d, x, y)
    return best[1:] if best else ((x0 + x1) / 2, (y0 + y1) / 2)


def legend(M, x, y, k, title="Grants paid per 1,000 homes"):
    f = font("schib-600", 12 * k); g = font("schib-700", 13 * k); w = 34 * k; h = 14 * k; W = w * len(BINS)
    M.panel(x, y, W + 28 * k, 70 * k, a=.95, r=4); M.text(x + 14 * k, y + 12 * k, title, g, ST["ink"])
    M.cairo_again(); c = M.c
    for i, (a, b, col) in enumerate(BINS):
        c.rectangle(x + 14 * k + i * w, y + 32 * k, w, h); c.set_source_rgb(*rgb(col)); c.fill_preserve(); c.set_source_rgba(*rgb("#13203A", .25)); c.set_line_width(.7 * k); c.stroke()
    M.ink()
    for i, (a, b, col) in enumerate(BINS):
        if i: q = M.size(str(a), f); M.text(x + 14 * k + i * w - q[0] / 2, y + 51 * k, str(a), f, ST["sub"])
    return W + 28 * k, 70 * k


def draw(job):
    u, key, reg, title, sub = job; R = rows(); mine = [r for r in R if reg is None or r["reg"] == reg]; out = {"kind": "region" if reg else "nation", "region": reg, "n": len(mine)}
    top = sorted(mine, key=lambda r: -r["v"]); out["top"] = [[r["n"], round(r["v"], 1)] for r in top[:5]]; out["low"] = [[r["n"], round(r["v"], 1)] for r in top[-3:]]
    bb = poly_bbox([q for r in mine for q in r["g"] if abs(area(q)) > 3e6])
    asp = (bb[2] - bb[0]) / (bb[3] - bb[1])
    for kind in ("desk", "phone", "share"):
        W, H, k = {"desk": (1440, 860 if reg else 1100, 1.27), "phone": (800, 900 if reg else 1000, 2.1), "share": (1200, 675, 1.6)}[kind]
        room = {"desk": (.04, .04, .04, .05) if asp > 1.35 else (.24, .03, .03, .04), "phone": (.03, .03, .03, .2 if reg else .17), "share": (.42, .05, .03, .06)}[kind]
        M = Map(bb, W, H, ST, k, room); c = M.c; c.set_source_rgb(*rgb(ST["sea"])); c.paint()
        land = Data.get("land"); M.path(land); c.set_source_rgb(*rgb("#F1F3F6")); c.fill()
        for r in R:
            on = r in mine
            M.path(r["g"]); c.set_source_rgb(*rgb(shade(r["v"]) if on else "#EDEFF3")); c.fill_preserve()
            c.set_line_width((1.0 if on else .5) * k * (1 if reg else .5)); c.set_source_rgba(*rgb("#FFFFFF" if on else "#C9D0DA", 1)); c.stroke()
        if reg:
            for r in mine: M.path(r["g"])
        c.new_path(); M.ink(); M._pins = ([], [], 0, {}, None, False)
        lx, ly = (18 * k, H - 70 * k - 34 * k) if kind != "phone" else (18 * k, H - 70 * k - 30 * k)
        LW = 34 * k * len(BINS) + 28 * k
        if kind == "desk":                            # the corner that hides least of the region
            pts = [M.xy(*p) for r in mine for q in r["g"] for p in q[::4]]; m = 18 * k; hh = 74 * k
            def hit(a, b): return sum(1 for x, y in pts if a - 8 < x < a + LW + 8 and b - 8 < y < b + hh + 8)
            lx, ly = min([(m, ly), (m, m), (W - LW - m, m)], key=lambda c: hit(*c))
        M.take((lx, ly, lx + LW, ly + 74 * k)); M.credit_box = M.size(CRED, font("schib-600", 7.6 * k)); M.take((0, H - 20 * k, W, H))
        if kind == "share":
            F = font("schib-800", 33 * k); y = 34 * k
            for line in title.split("\n"):
                M.text(24 * k, y, line, F, ST["title"]); y += 38 * k
            g = font("schib-500", 15 * k)
            for line in sub.split("\n"): M.text(24 * k, y + 8 * k, line, g, ST["sub"]); y += 21 * k
            M.take((0, 0, W * .4, y + 20 * k))
        # names: the highest first, then as many as fit inside their own shape
        n = 0; lim = {"desk": 40 if reg else 26, "phone": 13 if reg else 9, "share": 9 if reg else 6}[kind]
        for i, r in enumerate(top if reg else top[:14] + sorted(top[14:], key=lambda r: -r["a"])):
            if n >= lim: break
            e, nn = r["c"]; x, y = M.xy(e, nn); dark = r["v"] >= 6
            f = font("schib-700", (12.5 if kind != "share" else 12) * k); fv = font("schib-800", (14.5 if kind != "share" else 13.5) * k); v = f"{r['v']:.1f}"
            w1, h1, b1 = M.size(r["n"], f); w2, h2, b2 = M.size(v, fv); w = max(w1, w2); h = h1 + h2 + 4 * k
            b = (x - w / 2 - 2 * k, y - h / 2 - 2 * k, x + w / 2 + 2 * k, y + h / 2 + 2 * k)
            if not M.free(b): continue
            wide = math.sqrt(r["a"]) * M.k
            if i > 7 and w > wide * 1.25: continue
            M.take(b); out_of = w > wide * .92; halo = shade(r["v"]) if not out_of else "#FFFFFF"; ink = "#FFFFFF" if dark and not out_of else ST["ink"]
            M.text(x - w1 / 2, y - h / 2, r["n"], f, ink, halo, 2.4 * k); M.text(x - w2 / 2, y - h / 2 + h1 + 4 * k, v, fv, ink, halo, 2.4 * k); n += 1
        if kind != "share" or True: legend(M, lx, ly, k)
        M.credit(CRED)
        f = {"desk": f"assets/maps/{key}-map.webp", "phone": f"assets/maps/{key}-map-phone.webp", "share": f"assets/share/{key}.jpg"}[kind]
        M.save(os.path.join(SITE, f), 84 if kind != "share" else 82); out[kind] = f
    return u, out


REG = {"north-east": ("North East", "the North East"), "north-west": ("North West", "the North West"), "yorkshire": ("Yorkshire and The Humber", "Yorkshire"), "east-midlands": ("East Midlands", "the East Midlands"), "west-midlands": ("West Midlands", "the West Midlands"),
       "east-of-england": ("East of England", "the East of England"), "london": ("London", "London"), "south-east": ("South East", "the South East"), "south-west": ("South West", "the South West"), "wales": ("Wales", "Wales")}

if __name__ == "__main__":
    have = {r["reg"] for r in rows()}; J = []
    for s, (r, nm) in REG.items():
        r2 = next((x for x in have if x.lower().replace("&", "and").startswith(r.lower()[:9])), r); J.append((f"/heat-pump-grants-{s}", f"heat-pump-grants-{s}", r2, "Heat pump\ngrants in\n" + nm, "Grants paid per 1,000 homes,\nto September 2026"))
    J.append(("/heat-pump-grants-by-council", "heat-pump-grants-england-and-wales", None, "Heat pump\ngrants by\ncouncil", "Grants paid per 1,000 homes,\nto September 2026"))
    p = os.path.join(ROOT, "data/pictures.json"); man = json.load(open(p)) if os.path.exists(p) else {}
    with Pool(2) as q:
        for u, o in q.imap_unordered(draw, J): man[u] = o; print(u, o["top"][:3])
    json.dump(man, open(p, "w"), ensure_ascii=False, separators=(",", ":"), sort_keys=True)
