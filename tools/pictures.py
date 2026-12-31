"""Puts Wattwell's drawings and council maps on the pages, gives every page its own share picture and lists them in the sitemap.
Runs last on every deploy. The pictures are made by tools/drawings.py and tools/maps.py and described in data/pictures.json. Safe to run twice."""
import html, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from picturelib import *
S = Site(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "https://www.wattwell.co.uk", "Wattwell")
MAPCREDIT = 'Grants from the <a href="https://www.gov.uk/government/collections/boiler-upgrade-scheme-statistics" rel="noopener">official statistics</a>, homes from Census 2021. Contains National Statistics and OS data © Crown copyright and database right 2026.'
text = lambda x: re.sub(r"\s+", " ", html.unescape(TAG.sub("", x))).strip()


def keylist(m):
    return '<ol class="hkey">' + "".join(f'<li>{f"<a href={chr(34)}{h}{chr(34)}>{esc(a)}</a>" if h else f"<b>{esc(a)}</b>"} <span>{esc(b)}</span></li>' for a, b, h in m["key"]) + "</ol>"


def page(u, t):
    m = S.man.get(u); H = text(re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S).group(1))
    if not m: return S.head(u, t, "/assets/share/home-energy-house.jpg", S.man["/"]["alt"])
    if m["kind"] == "drawing":
        alt = m.get("alt") or H; at = m.get("at")
        if at == "hero":
            f = S.figure(u, m, alt, "", True, cls="hhouse", links=False, credit="").replace("<figcaption> <small></small></figcaption>", keylist(m))
            t = t.replace("<!--pic:slot-->", "<!--pic:slot-->" + f, 1)
        elif at:
            f = S.figure(u, m, alt, m["cap"], at == "top", links=False, credit="", extra=(f'<div class="phonekey">{keylist(m)}</div>' if m.get("key") else "")).replace(" <small></small>", "")
            if "<!--pic:here-->" in t: i = t.index("<!--pic:here-->") + 15
            elif at == "epc":
                x = re.search(r"<h2[^>]*>EPC C for every tenancy", t); i = x.start() if x else end_tag(t, t.find('<div class="ahead"'))
            else: i = end_tag(t, t.find('<div class="ahead"'))
            t = t[:i] + f + t[i:]
        return S.head(u, t, "/" + m["share"], alt if m.get("alt") else f"{H}. Drawing of a house with a heat pump, solar panels and a battery")
    top = ", ".join(f"{a} {b}" for a, b in m["top"][:3]); where = "England and Wales" if m["kind"] == "nation" else re.sub(r"^Heat pump grants in ", "", H)
    alt = f"Map of heat pump grants paid per 1,000 homes in each council in {where}. Highest: {top}"
    f = S.figure(u, m, alt, "Darker means more grants for every 1,000 homes.", True, links=False, credit=MAPCREDIT)
    i = end_tag(t, t.find('<div class="ahead"'))
    if i > 0: t = t[:i] + f + t[i:]
    return S.head(u, t, "/" + m["share"], alt)


def main():
    n = 0
    for loc in re.findall(r"<loc>([^<]+)</loc>", open(os.path.join(S.site, "sitemap.xml"), encoding="utf-8").read()):
        u = re.sub(r"\.html$", "", loc.replace(S.base, "")) or "/"; f = S.file(u)
        if not f: continue
        t = page(u, S.undo(open(f, encoding="utf-8").read())); open(f, "w", encoding="utf-8").write(t); n += 1
    print(f"pictures: {n} pages, {S.sitemap()} different pictures in the sitemap")


if __name__ == "__main__": main()
