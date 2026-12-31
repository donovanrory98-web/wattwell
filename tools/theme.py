"""Wattwell theme pass: one header, one footer and the same clean head on every page. Idempotent.
Runs after tools/build_live.py and tools/build_data.py (netlify.toml) and can be run by hand.
It also strips things the 2027 design retired: stock photos, the snow canvas, the Christmas bar,
FAQ structured data (Google retired FAQ rich results in 2026; the questions stay on the page) and old fonts."""
import pathlib, re, sys

SITE = pathlib.Path(__file__).resolve().parent.parent / "site"
LOGO = ('<svg viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="4" fill="#13203A"/>'
        '<path d="M7 21.5a9 9 0 0 1 18 0" fill="none" stroke="#F2A900" stroke-width="2.6" stroke-linecap="round"/>'
        '<path d="M16 21.5l5-6.2" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/><circle cx="16" cy="21.5" r="2.1" fill="#fff"/></svg>')
NAV = [("/heat-pump-grant-checker", "Grant checker"), ("/right-now", "Right now"), ("/guides/heat-pumps", "Heat pumps"), ("/guides/solar-panels", "Solar"), ("/guides/home-batteries", "Batteries"),
       ("/heat-pump-grants-by-council", "Grants by council"), ("/landlords", "Landlords"), ("/guides/", "All guides")]


def header(cur):
    links = "".join(f'<a href="{h}"{" aria-current=\"page\"" if h == cur else ""}>{t}</a>' for h, t in NAV)
    return (f'<header class="top"><div class="wrap"><a class="brand" href="/">{LOGO}Wattwell</a><nav class="nav" aria-label="Main">{links}</nav>'
            f'<a class="cta" href="/quotes">Get quotes</a><details class="menu"><summary>Menu</summary><div>{links}<a href="/quotes">Get quotes</a></div></details></div></header>')


FOOTER = ('<footer><div class="wrap">'
          f'<div><a class="brand" href="/">{LOGO}Wattwell</a><p style="margin-top:14px">An independent guide to heat pumps, solar panels and home batteries in the UK, and to the energy rules for landlords. '
          'Every figure is checked at its official source and dated. General information only, never advice on a particular home.</p></div>'
          '<div><h3>Guides</h3><ul><li><a href="/guides/heat-pumps">Heat pumps</a></li><li><a href="/guides/which-heat-pump">Which heat pump?</a></li><li><a href="/guides/solar-panels">Solar panels</a></li><li><a href="/guides/plug-in-solar">Plug-in solar</a></li><li><a href="/guides/home-batteries">Home batteries</a></li>'
          '<li><a href="/guides/boiler-upgrade-scheme">The heat pump grant</a></li><li><a href="/guides/9000-heat-pump-grant-oil-lpg">£9,000 for oil and LPG homes</a></li><li><a href="/guides/heat-pump-vs-oil-boiler-running-costs">Heat pump or oil boiler?</a></li><li><a href="/guides/heat-pump-tariffs">Heat pump tariffs</a></li><li><a href="/guides/vat-on-solar-and-heat-pumps-2027">VAT to 31 March 2027</a></li><li><a href="/landlords">Landlords: EPC C by 2030</a></li><li><a href="/guides/home-energy-jargon">Jargon buster</a></li></ul></div>'
          '<div><h3>Figures</h3><ul><li><a href="/right-now">Right now: deadlines and changes</a></li><li><a href="/heat-pump-grant-checker">Grant checker</a></li><li><a href="/heat-pump-grants-by-council">Heat pump grants by council</a></li>'
          '<li><a href="/boiler-upgrade-scheme-statistics">Grant figures, charted</a></li><li><a href="/guides/energy-price-cap-january-2027">January 2027 price cap</a></li><li><a href="/home-energy-events">Home energy events</a></li></ul></div>'
          '<div><h3>Wattwell</h3><ul><li><a href="/quotes">Get quotes</a></li><li><a href="/about">How we check, and how we\'re paid</a></li><li><a href="/for-installers">For installers</a></li>'
          '<li><a href="/privacy">Privacy</a></li><li><a href="/terms">Terms</a></li><li>rory@wattwell.co.uk</li></ul></div>'
          '<div class="base">&copy; 2027 Wattwell. Grants, VAT and rules change, so every page shows when we last checked it and links to the official source. '
          'Figures from DESNZ, Ofgem, ONS and GOV.UK, used under the Open Government Licence. We never arrange finance or insurance.</div>'
          '</div></footer>')
FAQ_LD = re.compile(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "FAQPage".*?</script>', re.S)


def path_of(p):
    rel = p.relative_to(SITE).as_posix()
    if rel == "index.html":
        return "/"
    if rel.endswith("/index.html"):
        return "/" + rel[:-10]                              # /guides/ is where Netlify serves guides/index.html
    return "/" + rel[:-5] if rel.endswith(".html") else "/" + rel


def run():
    n = 0
    for p in SITE.rglob("*.html"):
        s0 = s = p.read_text(encoding="utf-8")
        if "<body" not in s:
            continue
        cur = path_of(p)
        s = re.sub(r'<header class="top">.*?</header>', lambda m: header(cur), s, count=1, flags=re.S)
        s = re.sub(r"<footer>.*?</footer>", lambda m: FOOTER, s, count=1, flags=re.S)
        s = re.sub(r'<div class="xbar">.*?</div>\s*', "", s, flags=re.S)
        s = re.sub(r'<figure class="aph">.*?</figure>', "", s, flags=re.S)
        s = re.sub(r'<figure class="photo-hero">.*?</figure>', "", s, flags=re.S)
        s = re.sub(r'<canvas id="snow"[^>]*></canvas>', "", s)
        s = re.sub(r'<p class="cap bgcap">.*?</p>', "", s, flags=re.S)
        s = FAQ_LD.sub("", s)
        s = s.replace('<link rel="preconnect" href="https://images.unsplash.com">', "")
        s = s.replace('<link rel="stylesheet" href="/assets/vendor/leaflet.css">', "")
        s = s.replace('<link rel="preload" href="/assets/fonts/bricolage.woff2" as="font" type="font/woff2" crossorigin>',
                      '<link rel="preload" href="/assets/fonts/schibsted.woff2" as="font" type="font/woff2" crossorigin>')
        s = re.sub(r'<meta name="theme-color" content="[^"]*">', '<meta name="theme-color" content="#13203A">', s)
        s = s.replace("Photographs from Unsplash, credited on each page.", "")
        s = re.sub(r"<h1>(.*?)</h1>", lambda m: "<h1>" + re.sub(r"</?em>", "", m.group(1)) + "</h1>", s, count=1, flags=re.S)
        s = re.sub(r'<p class="kicker">([^<]*)</p>', lambda m: '<p class="kicker">' + m.group(1).replace(" · ", ": ") + "</p>", s)
        s = re.sub(r'<figure class="xph">.*?</figure>', "", s, flags=re.S)
        s = re.sub(r'<picture>(?:(?!</picture>).)*unsplash(?:(?!</picture>).)*</picture>', "", s, flags=re.S)
        s = re.sub(r'<img[^>]*images\.unsplash\.com[^>]*>', "", s)
        s = re.sub(r'<p class="cap[^"]*">Photo:(?:(?!</p>).)*</p>', "", s, flags=re.S)
        s = re.sub(r'"image": "https://images\.unsplash\.com[^"]*"', '"image": "https://www.wattwell.co.uk/assets/og.png"', s)
        s = re.sub(r'<meta property="og:image" content="https://images\.unsplash\.com[^"]*">', '<meta property="og:image" content="https://www.wattwell.co.uk/assets/og.png">', s)
        if s != s0:
            p.write_text(s, encoding="utf-8"); n += 1
    print("theme: updated", n, "pages")


if __name__ == "__main__":
    try:
        run()
    except Exception as ex:
        print("theme failed:", repr(ex), file=sys.stderr)
    sys.exit(0)
