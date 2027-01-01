"""Photographs, paper, the articles area and the newsletter. The same file is used on all the directory sites.

Runs on every deploy after tools/pictures.py (see netlify.toml), on the fresh copy Netlify makes each time. Nothing it makes is
committed: the repo keeps the plain pages. If it finds it has already run on a copy, it stops and changes nothing.

data/look.json says what goes where:
  photos      every photograph: its Unsplash address ("id"), its page there ("page"), who took it ("by") and what it shows ("alt").
              Free Unsplash licence only, never Unsplash+. "file" instead of "id" is a picture already in the site folder, and "pos" (top or bottom) is the
              part of it to keep when it's cut to a wide strip.
  hero        the homepage photograph, with the drawing it replaces taken off
  tops        page address -> the photograph across the top of that page
  articles    the articles page, and article address -> photograph ("notop" lists pages that keep the picture they have). A new article needs only its line on the articles page;
              it gets a photograph from "spare" until it has its own line here.
  undraw      pages whose drawing comes off, now there is a photograph
  home        which articles the homepage shows, and where
  news        the newsletter sign-up, above the footer
In a page or a builder, <!--lk:KEY:SHAPE--> puts a photograph exactly there.

Each photograph is downloaded once per build, cropped to shape, into the site folder, and Netlify's image service serves the
sizes. If a download fails, the page uses the photograph's own address on Unsplash instead. If Unsplash says the photograph has been
taken down, a spare one goes in its place. So there is never a gap."""
import concurrent.futures as cf, html, json, os, re, struct, sys, time, urllib.error, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
C = json.load(open(os.path.join(ROOT, "data", "look.json"), encoding="utf-8"))
S, PH = C["site"], C["photos"]
BASE, OUT = S["base"], S.get("out", "/assets/photos")
E = lambda s: html.escape(html.unescape(str(s)), quote=True)
TAG = re.compile(r"<[^>]+>")
text = lambda x: re.sub(r"\s+", " ", html.unescape(TAG.sub(" ", x))).strip()
SHAPE = {"hero": (1800, 1150), "top": (1800, 660), "phone": (960, 720), "card": (880, 600), "print": (760, 760), "tall": (760, 960), "share": (1200, 630)}
HOST = os.environ.get("LOOK_HOST", "https://images.unsplash.com")  # a stand-in address, for looking at pages without the internet


# ---------- getting the photographs ----------
def slug(k):
    return PH[k].get("name") or re.sub(r"[^a-z0-9]+", "-", PH[k]["alt"].lower()).strip("-")[:60]


def crop(k, w, h, q=78):
    p = PH[k]
    return f"{HOST}/{p['id']}?" + urllib.parse.urlencode({"auto": "compress", "fm": "jpg", "fit": "crop", "crop": p.get("crop", "entropy"), "w": w, "h": h, "q": q, "cs": "srgb"})


def path(k, shape):
    return f"{OUT}/{slug(k)}-{shape}.jpg"


def fetch(k, shape):
    """One crop of one photograph, as a file in the site folder. True if a real JPEG is there."""
    d = os.path.join(SITE, path(k, shape).lstrip("/"))
    if os.path.exists(d) and os.path.getsize(d) > 8000: return True
    os.makedirs(os.path.dirname(d), exist_ok=True)
    if MISS[0] >= 8 and not MISS[1]: return False  # Unsplash can't be reached today, so don't keep the deploy waiting
    for wait in (0, 2, 5):  # Unsplash turns some away when several sites build at once, so ask again more slowly
        time.sleep(wait)
        try:
            r = urllib.request.Request(crop(k, *SHAPE[shape]), headers={"User-Agent": S["ua"], "Accept": "image/jpeg"})
            b = urllib.request.urlopen(r, timeout=15).read()
            if b[:2] == b"\xff\xd8" and len(b) > 8000: open(d, "wb").write(b); MISS[1] += 1; return True
        except urllib.error.HTTPError as e:
            why = f"HTTP {e.code}"
            if e.code in (404, 410): GONE.add(k); break
        except Exception as e: why = f"{type(e).__name__} {str(e)[:60]}"
        else: why = "not a photograph"
    MISS[0] += 1; print("look: using Unsplash's own address for", k, shape, why); return False


GOT, MISS, GONE = {}, [0, 0], set()  # what we have; how many failed and how many worked; photographs Unsplash no longer has
def alive(k):
    """The photograph, or a spare one if it has been taken down."""
    return k if k not in GONE else next((s for s in A.get("spare", []) if s not in GONE), k)


def have(k, shape):
    if "file" in PH[k]: return True
    if (k, shape) not in GOT: GOT[k, shape] = fetch(k, shape)
    return GOT[k, shape]


def size(p):
    b = open(os.path.join(SITE, p.lstrip("/")), "rb").read(400000); i = 2
    while i < len(b) - 9:
        if b[i] != 0xFF: i += 1; continue
        m = b[i + 1]
        if m in (0xC0, 0xC1, 0xC2, 0xC3): h, w = struct.unpack(">HH", b[i + 5:i + 9]); return w, h
        i += 2 if m in (0xD8, 0x01, 0xFF) or 0xD0 <= m <= 0xD7 else 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
    return 1200, 800


def src(k, shape, w):
    """The address of a photograph at a given width, smallest sensible file first."""
    W, H = SHAPE[shape]; p = PH[k]
    if "file" in p:
        at = f"&amp;position={p['pos']}" if p.get("pos") and shape in ("top", "hero") else ""
        return f"/.netlify/images?url={urllib.parse.quote(p['file'], safe='/')}&amp;fit=cover{at}&amp;w={w}&amp;h={round(w * H / W)}&amp;q=72"
    if have(k, shape): return f"/.netlify/images?url={urllib.parse.quote(path(k, shape), safe='/')}&amp;w={w}&amp;q=72"
    return E(crop(k, w, round(w * H / W), 70))


def image(k, shape, sizes, first=False, alt=None):
    W, H = SHAPE[shape]; ws = [w for w in (380, 640, 960, 1400, 2000) if w <= W] + ([W] if W not in (380, 640, 960, 1400, 2000) else [])
    ss = ", ".join(f"{src(k, shape, w)} {w}w" for w in ws)
    a = E(PH[k]["alt"] if alt is None else alt); mid = ws[min(2, len(ws) - 1)]
    return (f'<img src="{src(k, shape, mid)}" srcset="{ss}" sizes="{sizes}" width="{W}" height="{H}" alt="{a}" '
            + ('fetchpriority="high"' if first else 'loading="lazy"') + ' decoding="async">')


def wide(k, shape, first=True, sizes="100vw"):
    """Across the page on a big screen, squarer on a phone."""
    W, H = SHAPE["phone"]; ss = ", ".join(f"{src(k, 'phone', w)} {w}w" for w in (480, 720, 960))
    return f'<picture><source media="(max-width:700px)" srcset="{ss}" sizes="100vw" width="{W}" height="{H}">{image(k, shape, sizes, first)}</picture>'


def credit(k):
    p = PH[k]
    if "credit" in p: return p["credit"]
    return f'Photo: <a href="https://unsplash.com/photos/{p["page"]}" rel="noopener">{E(p["by"])}</a>'


L0, L1 = "<!--look-->", "<!--/look-->"


# ---------- the articles ----------
A = C.get("articles", {})
HUB = A.get("page", "/guides/")


def file_of(u):
    p = u.strip("/")
    for q in ([p + ".html", p + "/index.html"] if p else ["index.html"]):
        if os.path.isfile(os.path.join(SITE, q)): return os.path.join(SITE, q)


def read_list(t):
    """Every article on the articles page as (group, address, title, line), however that site writes its list."""
    m = t[t.find("<main"):t.find("</main>")]; out, group = [], ""
    for x in re.finditer(r'<h2[^>]*>(?P<h>.*?)</h2>|<a class="guide-card[^>]*href="(?P<u>[^"]+)"[^>]*>(?P<c>.*?)</a>|<li>(?P<li>.*?)</li>', m, re.S):
        if x["h"] is not None: group = text(x["h"]); continue
        if x["u"]:
            c = x["c"]; g = re.search(r'class="eyebrow">(.*?)</span>', c, re.S); b = re.search(r"<b>(.*?)</b>", c, re.S); d = re.search(r'class="g-desc">(.*?)</span>', c, re.S)
            out.append((text(g[1]) if g else group, x["u"], text(b[1]) if b else "", text(d[1]) if d else "")); continue
        a = re.search(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', x["li"], re.S)
        if a and "crumb" not in x["li"] and group: out.append((group, a[1], text(a[2]), text(x["li"][a.end():]).lstrip(" .:")))
    fix = lambda u: re.sub(r"\.html$", "", urllib.parse.urljoin(HUB, u)) if not u.startswith("http") else u
    seen, res = set(), []
    for g, u, n, d in out:
        u = re.sub(r"/index$", "/", fix(u))
        if n and u not in seen and file_of(u): seen.add(u); res.append((g, u, A.get("titles", {}).get(u, n), d))
    return res


def photo_for(u, n=0):
    m = A.get("photos", {})
    if u in m: return alive(m[u])
    sp = A.get("spare") or list(PH); return alive(sp[sum(map(ord, u)) % len(sp)])


def card(u, title, line, tag="", big=False, n=0, sizes=None):
    k = photo_for(u, n); chip = PH[k].get("chip"); sz = sizes or ("(max-width:700px) 92vw, 640px" if big else "(max-width:700px) 92vw, 380px")
    return (f'<article class="lk-card{" lk-big" if big else ""}"><a href="{E(u)}"><span class="lk-print">{image(k, "card", sz, alt="")}' + (f'<span class="lk-chip">{chip}</span>' if chip else "") + "</span>"
            + (f'<span class="lk-tag">{E(tag)}</span>' if tag else "") + f'<span class="lk-t">{E(title)}</span>' + (f'<span class="lk-l">{E(line)}</span>' if line else "") + "</a></article>")


def hub(t, arts):
    """The articles page: the newest three large, then every article under its heading, each with a photograph."""
    lead = [a for u in A.get("lead", []) for a in arts if a[1] == u] or arts[:3]; groups = []
    for a in arts:
        if a[0] not in groups: groups.append(a[0])
    ids = {g: "a-" + re.sub(r"[^a-z0-9]+", "-", g.lower()).strip("-") for g in groups}
    chips = "".join(f'<a href="#{ids[g]}">{E(g)}</a>' for g in groups) if len(groups) > 2 else ""
    b = ('<div class="lk-hub">' + (f'<nav class="lk-chips" aria-label="Jump to">{chips}</nav>' if chips else "")
         + f'<h2 class="lk-h">{E(A.get("lead_title", "Start with these"))}</h2><div class="lk-grid lk-lead">' + "".join(card(u, n, d, g, i == 0) for i, (g, u, n, d) in enumerate(lead[:3])) + "</div>")
    for g in groups:
        b += f'<h2 class="lk-h" id="{ids[g]}">{E(g)}</h2><div class="lk-grid">' + "".join(card(u, n, d) for gg, u, n, d in arts if gg == g) + "</div>"
    b += "</div>"
    m0, m1 = t.find("<main"), t.find("</main>"); body = t[m0:m1]
    # keep everything up to the end of the opening lines, and swap the plain list for the cards
    x = list(re.finditer(r'<p class="lede">.*?</p>', body, re.S)); i = x[0].end() if x else body.find("</h1>") + 5
    first = re.search(r'<h2\b|<ul class="(?:guide-list|glist|which|wlist)|<div class="guides', body[i:]); j = i + first.start()
    last = max(body.rfind("</ul>") + 5, body.rfind('</a></div>') + 10)
    tail = body[last:]
    keep = re.search(r"<p[^>]*>.*?</p>", tail, re.S); after = f'<div class="wrap lk-after">{keep[0]}</div>' if keep else ""
    opened = body[:j]; closes = ""
    for tg in reversed(stack(opened)): closes += f"</{tg}>"
    json_ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": text(re.search(r"<h1[^>]*>(.*?)</h1>", body, re.S)[1]), "url": BASE + HUB,
               "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": BASE + u, "name": n} for i, (g, u, n, d) in enumerate(arts)]}}
    return t[:m0] + opened + closes + f'{L0}<div class="wrap">{b}</div><script type="application/ld+json">{json.dumps(json_ld, ensure_ascii=False).replace("<", chr(92) + "u003c")}</script>{L1}' + after + t[m1:]


VOID = {"img", "br", "input", "hr", "meta", "link", "source", "path", "circle", "rect"}
def stack(b):
    """The tags still open at the end of a piece of page, leaving out <main>."""
    st = []
    for x in re.finditer(r"<(/?)([a-zA-Z0-9]+)([^>]*)>", re.sub(r"<!--.*?-->", "", b, flags=re.S)):
        n = x[2].lower()
        if n in VOID or x[3].endswith("/"): continue
        if x[1]:
            if n in st: del st[len(st) - 1 - st[::-1].index(n):]
        else: st.append(n)
    return [n for n in st if n != "main"]


def more(u, arts):
    """Three more to read, at the foot of an article: same heading first, then the ones the homepage leads with."""
    me = next((a for a in arts if a[1] == u), None)
    if not me: return ""
    pool = [a for a in arts if a[0] == me[0] and a[1] != u] + [a for v in C.get("home", {}).get("show", []) for a in arts if a[1] == v and a[1] != u] + [a for a in arts if a[1] != u]
    pick = list(dict.fromkeys(pool))[:3]
    return f'{L0}<section class="lk-more"><div class="wrap"><h2 class="lk-h">More to read</h2><div class="lk-grid">' + "".join(card(v, n, d, g) for g, v, n, d in pick) + f"</div></div></section>{L1}"


def article_ld(t, u, k):
    """Tells Google this is an article, where the page doesn't already say so."""
    if not u.startswith(HUB) or re.search(r'"@type": ?"(?:Article|BlogPosting|NewsArticle)"', t): return ""
    h = re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S); m = re.search(r"<loc>" + re.escape(BASE + u) + r"(?:\.html)?</loc>\s*<lastmod>([\d-]+)", MAP)
    who = {"@type": "Organization", "name": S["name"], "url": BASE + "/"}
    d = {"@context": "https://schema.org", "@type": "Article", "headline": text(h[1])[:110], "mainEntityOfPage": BASE + u, "author": who, "publisher": who}
    if m: d["dateModified"] = m[1]
    if k and "file" not in PH[k] and have(k, "share"): d["image"] = BASE + path(k, "share")
    return f'{L0}<script type="application/ld+json">{json.dumps(d, ensure_ascii=False).replace("<", chr(92) + "u003c")}</script>{L1}'


# ---------- the newsletter ----------
def news(u):
    n = C.get("news")
    if not n or u in n.get("skip", []) or u.startswith("/thanks") or ("only" in n and u not in n["only"]): return ""
    form, trap, to = n.get("form", "newsletter"), n.get("trap", "website"), n.get("to", "/thanks-newsletter")
    k = alive(n["photo"]); chip = PH[k].get("chip")
    return (f'{L0}<section class="lk-news" aria-labelledby="lk-nh"><div class="wrap lk-news-in"><div class="lk-print lk-np">{image(k, "print", "(max-width:700px) 60vw, 300px")}' + (f'<span class="lk-chip">{chip}</span>' if chip else "") + "</div>"
            f'<div class="lk-nt"><h2 id="lk-nh">{n["title"]}</h2><p>{n["line"]}</p>'
            f'<form class="lk-form" name="{form}" method="POST" action="{to}" data-netlify="true" netlify-honeypot="{trap}">'
            f'<input type="hidden" name="form-name" value="{form}">' + (f'<input type="hidden" name="page" value="{E(u)}">' if form == "newsletter" else "") +
            f'<p class="lk-hp" aria-hidden="true"><label>Leave this empty <input name="{trap}" tabindex="-1" autocomplete="off"></label></p>'
            f'<label for="lk-em">Your email address</label><div class="lk-row"><input id="lk-em" name="email" type="email" autocomplete="email" required placeholder="you@example.com"><button type="submit">{E(n["button"])}</button></div>'
            f'<p class="lk-small">{n["small"]}</p></form></div></div></section>{L1}')


# ---------- the page ----------
def mark(t, c):
    """A class on <body>, once, for the styles to hold on to."""
    b = re.search(r"<body[^>]*>", t)[0]
    if re.search(rf'class="[^"]*\b{c}\b', b): return t
    return t.replace(b, b.replace('class="', f'class="{c} ', 1) if 'class="' in b else b.replace("<body", f'<body class="{c}"', 1), 1)


def share(t, k):
    """The photograph as the picture WhatsApp, Facebook and Google show for the page."""
    if "file" in PH[k] or not have(k, "share"): return t
    m = re.search(r"<!--pichead-->.*?<!--/pichead-->", t, re.S)
    if not m: return t
    b = m[0]; old = re.search(r'og:image" content="([^"]+)"', b); new = BASE + path(k, "share")
    oa = re.search(r'og:image:alt" content="([^"]*)"', b)
    if not old: return t
    b = b.replace(old[1], new); b = re.sub(r'(og:image:width" content=")\d+', r"\g<1>1200", b); b = re.sub(r'(og:image:height" content=")\d+', r"\g<1>630", b)
    b = re.sub(r'"width": \d+, "height": \d+', '"width": 1200, "height": 630', b)
    if oa:
        b = b.replace(oa[1], E(PH[k]["alt"]))
        b = re.sub(r'"caption": "(?:[^"\\]|\\.)*"', lambda _: '"caption": ' + json.dumps(PH[k]["alt"], ensure_ascii=False), b)
    return t.replace(m[0], b)


SEEN = {}
def top(t, u, k):
    """A photograph across the top, with the page on a sheet of paper over its lower edge."""
    SEEN.setdefault(u, []).append(path(k, "top"))
    f = f'{L0}<figure class="lk-top">{wide(k, "top")}<i class="lk-tear" aria-hidden="true"></i><figcaption>{credit(k)}</figcaption></figure>{L1}'
    m = re.search(r"<main[^>]*>", t); t = t[:m.end()] + f + t[m.end():]
    return mark(t, "lk-has")


def hero(t):
    h = C.get("hero"); k = alive(h["photo"]); SEEN.setdefault("/", []).append(path(k, "hero"))
    if h.get("drop"): t = re.sub(r"(<!--pic:slot-->)\s*<!--pic-->.*?<!--/pic-->", r"\1", t, count=1, flags=re.S)
    f = f'{L0}<figure class="lk-pic">{wide(k, "hero", sizes="68vw")}<i class="lk-tear" aria-hidden="true"></i><figcaption>{credit(k)}</figcaption></figure>{L1}'
    m = re.search(h["section"], t)
    if not m: return t
    tag = m[0]; t = t.replace(tag, re.sub(r'class="', 'class="lk-hero ', tag, count=1) + f, 1)
    if h.get("wrap"): t = t.replace(h["wrap"], h["wrap"].replace('class="', 'class="lk-in ', 1), 1)
    if h.get("note"): t = re.sub(h["note"], lambda x: re.sub(r'class="', 'class="lk-note ', x[0], count=1) if 'class="' in x[0] else x[0].replace("<div>", '<div class="lk-note">', 1), t, count=1)
    return t


def strip(arts):
    h = C.get("home")
    if not h: return ""
    pick = [a for v in h["show"] for a in arts if a[1] == v][:h.get("n", 4)]
    return (f'{L0}<section class="lk-strip" aria-labelledby="lk-sh"><div class="wrap"><div class="lk-sh"><h2 id="lk-sh">{h["title"]}</h2><a class="lk-all" href="{HUB}">{E(h.get("all", "All the articles"))}</a></div>'
            f'<div class="lk-grid lk-lead">' + "".join(card(u, n, d, g, i == 0) for i, (g, u, n, d) in enumerate(pick)) + f"</div></div></section>{L1}")


def nav(t):
    a, b = S.get("nav", ["Guides", "Articles"]); m = re.search(r"<header.*?</header>", t, re.S)
    if m and a != b: t = t.replace(m[0], re.sub(rf">\s*{re.escape(a)}\s*</a>", f">{b}</a>", m[0]), 1)
    return re.sub(r'(<nav[^>]*(?:crumb)[^>]*>.*?</nav>)', lambda x: re.sub(r">Guides<", f">{b}<", x[0]), t, count=1, flags=re.S)


def about(t):
    """Who took every photograph, on the About page."""
    li = "".join(f'<li>{E(p["alt"])}. {credit(k)}</li>' for k, p in PH.items() if "file" not in p)
    b = f'{L0}<section class="lk-who"><div class="wrap"><h2 id="photographs-by">Who took the photographs</h2><p>{S.get("who", "These are real photographs, free to use under the Unsplash licence. They show the sort of thing we write about, and were not taken at any business we list.")}</p><ul>{li}</ul></div></section>{L1}'
    return t.replace("</main>", b + "</main>", 1)


def sitemap():
    p = os.path.join(SITE, "sitemap.xml"); s = open(p, encoding="utf-8").read(); n = 0
    def add(x):
        nonlocal n
        u = re.sub(r"\.html$", "", re.sub(r"/index(?:\.html)?$", "/", x[2].replace(BASE, ""))) or "/"; new = ""
        for q in dict.fromkeys(SEEN.get(u, [])):
            if os.path.exists(os.path.join(SITE, q.lstrip("/"))) and q not in x[1]: new += f"<image:image><image:loc>{BASE}{q}</image:loc></image:image>"; n += 1
        return x[1] + new + "</url>"
    if "xmlns:image" not in s: s = re.sub(r"<urlset\b", '<urlset xmlns:image="http://www.google.com/schemas/sitemap-image/1.1"', s, count=1)
    s = re.sub(r"(<url>\s*<loc>([^<]+)</loc>.*?)</url>", add, s, flags=re.S); open(p, "w", encoding="utf-8").write(s); return n


MAP = ""
def main():
    global MAP
    MAP = open(os.path.join(SITE, "sitemap.xml"), encoding="utf-8").read()
    hp = file_of(HUB); ht = open(hp, encoding="utf-8").read()
    if L0 in ht: print("look: already done on this copy, so nothing changed"); return
    arts = read_list(ht)
    tops, am = C.get("tops", {}), {}
    for g, u, n, d in arts: am[u] = photo_for(u)
    need = {(C["hero"]["photo"], s) for s in ("hero", "phone", "share")} if C.get("hero") else set()
    for u, k in list(tops.items()) + ([(u, k) for u, k in am.items() if u not in A.get("notop", [])] if A.get("tops", True) else []): need |= {(k, "top"), (k, "phone"), (k, "share")}
    need |= {(k, "card") for k in am.values()}
    if C.get("news"): need.add((C["news"]["photo"], "print"))
    with cf.ThreadPoolExecutor(4) as ex: list(ex.map(lambda x: have(*x), [x for x in need if x[0] in PH]))
    done = 0
    for d, _, fs in os.walk(SITE):
        for f in fs:
            if not f.endswith(".html"): continue
            p = os.path.join(d, f); t = t0 = open(p, encoding="utf-8").read()
            if "<main" not in t or "</main>" not in t or "data-nolook" in t: continue
            u = "/" + os.path.relpath(p, SITE).replace(os.sep, "/"); u = re.sub(r"(?:index)?\.html$", "", u) if u.endswith("index.html") else u[:-5]
            if u in C.get("undraw", []): t = re.sub(r"<!--pic-->(?:(?!<!--/pic-->).)*<!--/pic-->", lambda m: m[0] if "/maps/" in m[0] else "", t, flags=re.S)
            t = re.sub(r"<!--lk:([a-z0-9-]+):([a-z]+)-->", lambda m: m[0] + f'{L0}{image(alive(m[1]), m[2], "(max-width:700px) 92vw, 380px")}{L1}' if m[1] in PH and m[2] in SHAPE else "", t)
            if u == "/" and C.get("hero"): t = share(hero(t), alive(C["hero"]["photo"]))
            if u == "/" and C.get("home"):
                m = re.search(C["home"]["before"], t); i = m.start() if m else t.find("</main>"); t = t[:i] + strip(arts) + t[i:]
            if u == HUB and arts: t = mark(hub(t, arts), "lk-hubpage")
            k = tops.get(u) or (am.get(u) if A.get("tops", True) and u not in A.get("notop", []) else None)
            if k: k = alive(k); t = share(top(t, u, k), k)
            if u in am:
                i = t.find("</main>"); t = t[:i] + more(u, arts) + t[i:]; t = t.replace("</head>", article_ld(t, u, k) + "</head>", 1)
            if u == S.get("about", "/about"): t = about(t)
            t = nav(t); n = news(u)
            if n:
                i = t.find("<footer"); t = t[:i] + n + t[i:] if i > 0 else t
            if t != t0: open(p, "w", encoding="utf-8").write(t); done += 1
    cp = os.path.join(SITE, S["css"].lstrip("/")); c = open(cp, encoding="utf-8").read()
    c = re.sub(r"\n?/\* look:start \*/.*?/\* look:end \*/\n?", "", c, flags=re.S).rstrip()
    open(cp, "w", encoding="utf-8").write(c + "\n/* look:start */\n" + open(os.path.join(ROOT, "tools", "look.css"), encoding="utf-8").read().strip() + "\n/* look:end */\n")
    print(f"look: {done} pages, {len(arts)} articles, {sum(GOT.values())} of {len(GOT)} photographs downloaded, {sitemap()} added to the sitemap")


if __name__ == "__main__": main()
