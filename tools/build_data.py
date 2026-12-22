"""Wattwell data pages, built from official statistics in data/official/ (never edited by hand on the page).

Writes:
  site/heat-pump-grants-by-council.html      every council in England and Wales: grants paid, per 1,000 homes, trend, oil and LPG heating
  site/boiler-upgrade-scheme-statistics.html the national grant figures: monthly applications, costs, budget left
  site/data/heat-pump-grants-by-council.csv  the same table to download
  the homepage data block between <!--data:start--> and <!--data:end-->
  sitemap entries for the new pages (and removes retired /events/ pages)
Pages are written with an empty <header class="top"></header> and <footer></footer>; tools/theme.py fills them.
Update data/official/*.csv and *.json when DESNZ publishes (monthly, around the third Thursday) and Ofgem
updates its monthly scheme page, then rebuild. Never fails the build.
"""
import csv, datetime as dt, html, json, math, os, re, sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SITE = os.path.join(ROOT, "site")
BASE = "https://www.wattwell.co.uk"
E = lambda s: html.escape(str(s), quote=True)
TODAY = dt.date.today()


def num(v):
    try:
        return int(v)
    except Exception:
        return None


def load():
    rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "official", "bus_councils.csv"), encoding="utf-8")))
    nat = json.load(open(os.path.join(ROOT, "data", "official", "bus_national.json"), encoding="utf-8"))
    for r in rows:
        r["total"] = num(r["bus_total_to_sep26"]); r["y24"] = num(r["fy24_25"]); r["y25"] = num(r["fy25_26"])
        r["hh"] = num(r["households21"])
        r["per1000"] = (r["total"] / r["hh"] * 1000) if (r["total"] is not None and r["hh"]) else None
        r["oilf"] = float(r["oil"]) if r["oil"] else None
        r["lpgf"] = float(r["lpg"]) if r["lpg"] else None
        r["chg"] = ((r["y25"] - r["y24"]) / r["y24"] * 100) if (r["y24"] and r["y25"] is not None and r["y24"] >= 20) else None
    return rows, nat


def supp(v):
    return {"[c1]": "1 to 4", "[c2]": "withheld"}.get(v, v)


def money_m(v):
    return f"£{v / 1e6:,.1f}m"


def shell(path, title, desc, body, ld):
    lds = "".join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace("<", "\\u003c") + "</script>" for x in ld)
    url = BASE + "/" + path.replace(".html", "")
    return f"""<!doctype html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}"><meta property="og:type" content="article"><meta property="og:site_name" content="Wattwell"><meta property="og:locale" content="en_GB">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}">
<meta name="theme-color" content="#13203A"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon.ico" sizes="32x32"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/fonts/schibsted.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/assets/site.css">{lds}
</head><body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"></header>
<main id="main">{body}</main>
<footer></footer>
<script src="/assets/site.js" defer></script>
</body></html>
"""


def bars_svg(points, hi_label=None, h=220, label_every=3):
    """points: [(label, value)]; vertical bars, ink with the highlighted label in amber."""
    w = 760; pad_l, pad_b, pad_t = 44, 26, 10
    top = max(v for _, v in points) or 1
    step = 10 ** max(0, int(math.log10(top)) - 0)
    nice = math.ceil(top / step) * step
    if nice / 4 < step / 2: nice = math.ceil(top / (step / 2)) * (step / 2)
    n = len(points); bw = (w - pad_l) / n
    out = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-hidden="true">']
    for k in range(5):
        y = pad_t + (h - pad_t - pad_b) * k / 4; val = nice * (1 - k / 4)
        out.append(f'<line class="grid" x1="{pad_l}" x2="{w}" y1="{y:.1f}" y2="{y:.1f}"/><text x="{pad_l - 6}" y="{y + 4:.1f}" text-anchor="end">{val:,.0f}</text>')
    for i, (lab, v) in enumerate(points):
        bh = (h - pad_t - pad_b) * v / nice; x = pad_l + i * bw + bw * .14
        out.append(f'<rect class="bar{" hi" if lab == hi_label else ""}" x="{x:.1f}" y="{h - pad_b - bh:.1f}" width="{bw * .72:.1f}" height="{bh:.1f}"/>')
        if i % label_every == 0 or lab == hi_label:
            out.append(f'<text x="{x + bw * .36:.1f}" y="{h - 8}" text-anchor="middle">{E(lab)}</text>')
    out.append("</svg>")
    return "".join(out)


def hbars(items, fmt=lambda v: f"{v:,}", hi=None):
    top = max(v for _, v in items) or 1
    return '<ol class="hbars">' + "".join(
        f'<li class="{"hi" if k == hi else ""}"><span>{E(k)}</span><span class="b" aria-hidden="true"><i style="width:{100 * v / top:.1f}%"></i></span><span class="v">{fmt(v)}</span></li>'
        for k, v in items) + "</ol>"


def corr(xs, ys):
    n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(xs, ys)); sx = math.sqrt(sum((a - mx) ** 2 for a in xs)); sy = math.sqrt(sum((b - my) ** 2 for b in ys))
    return sxy / (sx * sy) if sx and sy else 0


def main():
    rows, nat = load()
    src = nat["sources"]; bus = src["bus_stats"]; ofg = src["ofgem_update"]; cen = src["census_ts046"]
    full = [r for r in rows if r["per1000"] is not None and r["hh"] >= 10000]
    top10 = sorted(full, key=lambda r: -r["per1000"])[:10]
    eng = [r for r in rows if r["code"].startswith("E")]
    total = sum(r["total"] for r in rows)
    hh_all = sum(r["hh"] for r in rows if r["hh"])
    avg = total / hh_all * 1000
    r_oil = corr([r["oilf"] for r in full if r["oilf"] is not None], [r["per1000"] for r in full if r["oilf"] is not None])
    regions = {}
    for r in rows:
        g = regions.setdefault(r["region"], [0, 0]); g[0] += r["total"]; g[1] += r["hh"] or 0
    reg_rate = sorted(((k, v[0] / v[1] * 1000) for k, v in regions.items()), key=lambda kv: -kv[1])
    most = max(rows, key=lambda r: r["total"])
    monthly = nat["monthly"]; rec = max(monthly, key=lambda m: m["applications"])
    m_abbr = lambda m: m["month"][:3] + " " + m["month"][-2:]
    ofgd = nat["ofgem"]; cost = nat["ashp_cost_by_quarter"][-1]
    upd = f'Figures: DESNZ Boiler Upgrade Scheme statistics ({bus["release"]} release) and Ofgem\'s monthly scheme update of {ofg["last_updated"]}. Checked {bus["checked"]}.'

    # ---- council table page
    trs = []
    for r in sorted(rows, key=lambda r: -(r["per1000"] or 0)):
        chg = "" if r["chg"] is None else f'{r["chg"]:+.0f}%'
        trs.append(f'<tr data-region="{E(r["region"])}"><th scope="row">{E(r["name"])}' + (f'<br><small class="note">{E(r["county"])}</small>' if r["county"] else "") + f'</th><td>{E(r["region"])}</td>'
                   f'<td class="n" data-v="{r["total"]}">{r["total"]:,}</td>'
                   f'<td class="n" data-v="{r["per1000"] or 0:.2f}">' + (f'<span class="rowbar" style="width:{min(60, (r["per1000"] or 0) * 3.5):.0f}px"></span>{r["per1000"]:.1f}' if r["per1000"] is not None else "") + '</td>'
                   f'<td class="n" data-v="{r["y25"] if r["y25"] is not None else -1}">{E(supp(r["fy25_26"]))}</td><td class="n" data-v="{r["chg"] if r["chg"] is not None else -999:.1f}">{chg}</td>'
                   f'<td class="n" data-v="{r["oilf"] or 0}">{r["oil"]}%</td><td class="n" data-v="{r["lpgf"] or 0}">{r["lpg"]}%</td></tr>')
    region_opts = "".join(f'<option>{E(k)}</option>' for k in sorted(regions))
    body = (f'<div class="wrap"><div class="ahead"><p class="crumb"><a href="/">Wattwell</a> / Grants by council</p>'
            f'<h1>Heat pump grants by council, England and Wales</h1>'
            f'<p class="lede">How many Boiler Upgrade Scheme grants have been paid in every council area since May 2022, how that compares with the number of homes, and how many homes there still heat with oil or LPG. {total:,} grants in all, to the end of September 2026.</p>'
            f'<p class="upd">{E(upd)}</p></div>'
            '<div class="art" style="grid-template-columns:minmax(0,1fr)"><div style="min-width:0">'
            f'<div class="two" style="margin-bottom:36px"><div class="prose"><p><b>Your region in detail:</b> <a href="/heat-pump-grants-north-east">North East</a>, <a href="/heat-pump-grants-north-west">North West</a>, <a href="/heat-pump-grants-yorkshire">Yorkshire</a>, <a href="/heat-pump-grants-east-midlands">East Midlands</a>, <a href="/heat-pump-grants-west-midlands">West Midlands</a>, <a href="/heat-pump-grants-east-of-england">East of England</a>, <a href="/heat-pump-grants-london">London</a>, <a href="/heat-pump-grants-south-east">South East</a>, <a href="/heat-pump-grants-south-west">South West</a>, <a href="/heat-pump-grants-wales">Wales</a>. Or <a href="/heat-pump-grant-checker">check which grant your home can get</a>.</p><h2>What the figures show</h2>'
            f'<p>Across England and Wales, {avg:.1f} grants have been paid for every 1,000 homes. {E(top10[0]["name"])} leads at {top10[0]["per1000"]:.1f} per 1,000, followed by {E(top10[1]["name"])} ({top10[1]["per1000"]:.1f}) and {E(top10[2]["name"])} ({top10[2]["per1000"]:.1f}). {E(most["name"])} has had the most grants of any council: {most["total"]:,}.</p>'
            f'<p>Grants follow oil. Councils where more homes rely on oil-fired central heating have had more grants per home (correlation {r_oil:.2f} across {len(full)} councils). Homes on oil or LPG can get £9,000 rather than £7,500 until 31 March 2027.</p>'
            f'<p>The {E(reg_rate[0][0])} has the highest rate of any region ({reg_rate[0][1]:.1f} per 1,000 homes); {E(reg_rate[-1][0])} the lowest ({reg_rate[-1][1]:.1f}).</p></div>'
            f'<figure class="chart"><figcaption>Grants paid per 1,000 homes, by region</figcaption>{hbars([(k, round(v, 1)) for k, v in reg_rate], fmt=lambda v: f"{v:.1f}")}<p class="src">Grants paid May 2022 to September 2026 (DESNZ table Q1.2) divided by households in Census 2021.</p></figure></div>'
            '<div class="filters"><label>Find a council<input id="q" type="search" placeholder="Start typing a name" autocomplete="off"></label>'
            f'<label>Region<select id="rg"><option value="">All regions</option>{region_opts}</select></label>'
            '<a class="btn line" href="/data/heat-pump-grants-by-council.csv" download>Download the table (CSV)</a></div>'
            '<div class="tbl"><table id="t"><thead><tr><th scope="col">Council</th><th scope="col">Region</th>'
            '<th scope="col" class="n"><button type="button">Grants paid</button></th><th scope="col" class="n" aria-sort="descending"><button type="button">Per 1,000 homes</button></th>'
            '<th scope="col" class="n"><button type="button">2025/26</button></th><th scope="col" class="n"><button type="button">Change on 2024/25</button></th>'
            '<th scope="col" class="n"><button type="button">Homes on oil</button></th><th scope="col" class="n"><button type="button">Homes on LPG</button></th></tr></thead>'
            f'<tbody>{"".join(trs)}</tbody></table></div>'
            '<p class="note" style="margin-top:12px">Grants paid: Boiler Upgrade Scheme redemptions paid for heat pumps, May 2022 to September 2026 (DESNZ, table Q1.2), and by financial year (table A1.7). "1 to 4" and "withheld" are the department\'s own suppression to protect privacy. '
            'Per 1,000 homes and the oil and LPG shares use households in Census 2021 (ONS, TS046): homes whose only central heating is oil, or tank or bottled gas. Change is shown where a council had at least 20 grants in 2024/25.</p>'
            f'<div class="sources"><p><b>Sources</b>, checked {E(bus["checked"])}:</p><ol><li><a href="{E(bus["url"])}" rel="noopener">{E(bus["name"])}</a></li><li><a href="{E(cen["url"])}" rel="noopener">{E(cen["name"])}</a></li></ol>'
            '<p>You are welcome to use this table, with a link to this page. It contains public sector information licensed under the Open Government Licence v3.0.</p></div>'
            '<p style="margin-top:24px">Thinking about a heat pump? Start with <a href="/guides/heat-pumps">how they work and what they cost</a>, then <a href="/guides/boiler-upgrade-scheme">who qualifies for the grant</a>.</p>'
            '</div></div></div>'
            '<script>(function(){var t=document.getElementById("t");if(!t)return;var tb=t.tBodies[0],rows=[].slice.call(tb.rows),q=document.getElementById("q"),rg=document.getElementById("rg");'
            'function f(){var s=(q.value||"").toLowerCase(),g=rg.value;rows.forEach(function(r){r.hidden=!((!s||r.cells[0].textContent.toLowerCase().indexOf(s)>-1)&&(!g||r.dataset.region===g))})}'
            'q.addEventListener("input",f);rg.addEventListener("change",f);'
            '[].forEach.call(t.tHead.rows[0].cells,function(th,i){var b=th.querySelector("button");if(!b)return;b.addEventListener("click",function(){var d=th.getAttribute("aria-sort")==="descending"?"ascending":"descending";'
            '[].forEach.call(t.tHead.rows[0].cells,function(x){x.removeAttribute("aria-sort")});th.setAttribute("aria-sort",d);'
            'rows.sort(function(a,b){var x=parseFloat(a.cells[i].dataset.v),y=parseFloat(b.cells[i].dataset.v);return d==="descending"?y-x:x-y});rows.forEach(function(r){tb.appendChild(r)})})})})();</script>')
    ld = [{"@context": "https://schema.org", "@type": "Dataset", "name": "Heat pump grants by council, England and Wales",
           "description": "Boiler Upgrade Scheme heat pump grants paid in every council area of England and Wales, May 2022 to September 2026, per 1,000 homes, by financial year, with the share of homes heated by oil or LPG (Census 2021).",
           "url": BASE + "/heat-pump-grants-by-council", "creator": {"@type": "Organization", "name": "Wattwell", "url": BASE + "/"},
           "isBasedOn": [bus["url"], cen["url"]], "spatialCoverage": "England and Wales", "temporalCoverage": "2022-05/2026-09",
           "license": "https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/",
           "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": BASE + "/data/heat-pump-grants-by-council.csv"}]},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Wattwell", "item": BASE + "/"}, {"@type": "ListItem", "position": 2, "name": "Grants by council", "item": BASE + "/heat-pump-grants-by-council"}]}]
    pages = {"heat-pump-grants-by-council.html": shell("heat-pump-grants-by-council.html", "Heat Pump Grants by Council, England & Wales | Wattwell",
             "Heat pump grants paid in every council area of England and Wales: totals, per 1,000 homes, year by year, and how many homes heat with oil or LPG.", body, ld)}
    os.makedirs(os.path.join(SITE, "data"), exist_ok=True)
    with open(os.path.join(SITE, "data", "heat-pump-grants-by-council.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["council_code", "council", "county", "region", "heat_pump_grants_paid_may2022_sep2026", "grants_2024_25", "grants_2025_26", "households_census2021", "grants_per_1000_households", "pct_homes_oil_only_heating", "pct_homes_lpg_only_heating"])
        for r in rows:
            w.writerow([r["code"], r["name"], r["county"], r["region"], r["total"], r["fy24_25"], r["fy25_26"], r["hh"], f'{r["per1000"]:.2f}' if r["per1000"] is not None else "", r["oil"], r["lpg"]])
        w.writerow([]); w.writerow([f"Sources: {bus['name']} ({bus['url']}), tables Q1.2 and A1.7; {cen['name']} ({cen['url']}). Compiled by Wattwell (wattwell.co.uk) on {bus['checked']}. Open Government Licence v3.0."])

    # ---- national statistics page
    last24 = monthly[-24:]
    fuel = sorted(nat["fuel_displaced_ashp"].items(), key=lambda kv: -kv[1])
    off = nat["gas_grid_ashp"]["Off gas grid"]; on = nat["gas_grid_ashp"]["On gas grid"]
    spent = list(ofgd["spent_by_year"].items())
    quarters = nat["ashp_cost_by_quarter"]
    st = nat["status"]
    body = (f'<div class="wrap"><div class="ahead"><p class="crumb"><a href="/">Wattwell</a> / Grant figures</p>'
            f'<h1>Boiler Upgrade Scheme statistics</h1>'
            f'<p class="lede">The official figures for the heat pump grant in England and Wales, as charts: applications each month, what installs cost, which fuels heat pumps are replacing, and how much of this year\'s budget is left.</p>'
            f'<p class="upd">{E(upd)}</p></div>'
            '<div class="meters">'
            f'<div class="meter"><span class="k">Applications in {E(rec["month"])}, the most in any month</span><span class="v">{rec["applications"]:,}</span><span class="s">DESNZ table M1.1</span></div>'
            f'<div class="meter"><span class="k">Vouchers issued since May 2022</span><span class="v">{st["vouchers_issued"]:,}</span><span class="s">DESNZ table 1.1</span></div>'
            f'<div class="meter"><span class="k">Grants paid so far</span><span class="v">{money_m(ofgd["grants_paid"])}</span><span class="s">Ofgem, updated {E(ofg["last_updated"])}</span></div>'
            f'<div class="meter alert"><span class="k">Budget left for 2026/27</span><span class="v">{money_m(ofgd["remaining_2026_27"])}</span><span class="s">Ofgem. {E(ofgd["remaining_note"])}</span></div>'
            '</div>'
            '<div class="art" style="grid-template-columns:minmax(0,1fr)"><div style="min-width:0;display:grid;gap:36px">'
            f'<figure class="chart"><figcaption>Grant applications each month, last two years</figcaption>{bars_svg([(m_abbr(m), m["applications"]) for m in last24], hi_label=m_abbr(rec))}'
            f'<p class="src">Voucher applications received, all technologies (DESNZ table M1.1). Applications jumped from July 2026, when the £9,000 grant for homes on oil and LPG began. {E(monthly[-1]["month"])}: {monthly[-1]["applications"]:,}, against {monthly[-13]["applications"]:,} a year earlier.</p></figure>'
            '<div class="two">'
            f'<figure class="chart"><figcaption>What an air source heat pump install cost, before the grant</figcaption>{hbars([(q["quarter"], q["median"]) for q in quarters[-8:]], fmt=lambda v: f"£{v:,}", hi=quarters[-1]["quarter"])}'
            f'<p class="src">Median cost of air-to-water heat pump installs paid through the scheme, by quarter (DESNZ table Q1.1A). In {E(cost["quarter"])}, half cost between £{cost["lower_quartile"]:,} and £{cost["upper_quartile"]:,}.</p></figure>'
            f'<figure class="chart"><figcaption>What the heat pump replaced</figcaption>{hbars(fuel, hi="Oil")}'
            f'<p class="src">Air-to-water heat pump grants paid, by the heating fuel they replaced (DESNZ table 1.3). {off / (on + off) * 100:.0f}% went to homes off the gas grid (table 1.6).</p></figure>'
            '</div><div class="two">'
            f'<figure class="chart"><figcaption>Grant budget spent each scheme year</figcaption>{hbars([(k, v) for k, v in spent], fmt=money_m)}'
            f'<p class="src">Ofgem monthly scheme update, last updated {E(ofg["last_updated"])}. Remaining for 2026/27 (to 31 March 2027): {money_m(ofgd["remaining_2026_27"])}.</p></figure>'
            '<div class="prose"><h2>The grants on offer</h2><div class="tbl"><table><thead><tr><th>Grant</th><th>For</th></tr></thead><tbody>'
            + "".join(f'<tr><td class="n"><b>£{g["amount"]:,}</b></td><td>{E(g["what"])}' + (f', until {E(g["until"])}' if g.get("until") else "") + '</td></tr>' for g in nat["grants"]) +
            '</tbody></table></div><p style="margin-top:14px">Your installer applies for the grant and takes it off your quote. They must be MCS certified. <a href="/guides/boiler-upgrade-scheme">Who qualifies, and how it works</a>.</p></div>'
            '</div>'
            f'<div class="sources"><p><b>Sources</b>, checked {E(bus["checked"])}:</p><ol><li><a href="{E(bus["url"])}" rel="noopener">{E(bus["name"])}</a></li><li><a href="{E(ofg["url"])}" rel="noopener">{E(ofg["name"])}</a>, last updated {E(ofg["last_updated"])}</li><li><a href="{E(src["ofgem_grants"]["url"])}" rel="noopener">{E(src["ofgem_grants"]["name"])}</a></li></ol>'
            '<p>We update this page when DESNZ and Ofgem publish new figures. You are welcome to use the charts and figures, with a link to this page. Contains public sector information licensed under the Open Government Licence v3.0.</p>'
            '<p>See the figures for your area: <a href="/heat-pump-grants-by-council">heat pump grants by council</a>.</p></div>'
            '</div></div></div>')
    ld = [{"@context": "https://schema.org", "@type": "Dataset", "name": "Boiler Upgrade Scheme statistics, charted",
           "description": "Monthly Boiler Upgrade Scheme applications, median install costs, fuels replaced and budget spent and remaining, from DESNZ and Ofgem.",
           "url": BASE + "/boiler-upgrade-scheme-statistics", "creator": {"@type": "Organization", "name": "Wattwell", "url": BASE + "/"},
           "isBasedOn": [bus["url"], ofg["url"]], "spatialCoverage": "England and Wales", "temporalCoverage": "2022-05/2026-10",
           "license": "https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/"}]
    pages["boiler-upgrade-scheme-statistics.html"] = shell("boiler-upgrade-scheme-statistics.html", "Boiler Upgrade Scheme Statistics, Charted | Wattwell",
        f"Heat pump grant figures as charts: {rec['applications']:,} applications in {rec['month']}, median install costs, fuels replaced and {money_m(ofgd['remaining_2026_27'])} of the 2026/27 budget left.", body, ld)
    for rel, txt in pages.items():
        open(os.path.join(SITE, rel), "w", encoding="utf-8").write(txt)

    # ---- homepage data block
    block = ('<!--data:start--><section class="sec wash" id="figures"><div class="wrap"><div class="head"><h2>Where the heat pump grants are going</h2>'
             f'<p class="lede">{total:,} grants paid in England and Wales so far. Applications hit a record {rec["applications"]:,} in {E(rec["month"])}, after the £9,000 grant for homes on oil and LPG began in July.</p></div>'
             '<div class="two">'
             f'<figure class="chart"><figcaption>Grants paid per 1,000 homes: the ten highest council areas</figcaption>{hbars([(r["name"], round(r["per1000"], 1)) for r in top10], fmt=lambda v: f"{v:.1f}")}'
             f'<p class="src">DESNZ table Q1.2, May 2022 to September 2026, and Census 2021 households. Average: {avg:.1f}. <a href="/heat-pump-grants-by-council">See every council</a>.</p></figure>'
             f'<figure class="chart"><figcaption>Grant applications each month</figcaption>{bars_svg([(m_abbr(m), m["applications"]) for m in last24], hi_label=m_abbr(rec), h=240, label_every=4)}'
             f'<p class="src">DESNZ table M1.1. <a href="/boiler-upgrade-scheme-statistics">All the grant figures, charted</a>.</p></figure>'
             '</div></div></section><!--data:end-->')
    hp = os.path.join(SITE, "index.html")
    s = open(hp, encoding="utf-8").read()
    if "<!--data:start-->" in s:
        s = re.sub(r"<!--data:start-->.*?<!--data:end-->", lambda m: block, s, flags=re.S)
        open(hp, "w", encoding="utf-8").write(s)

    # ---- sitemap
    sp = os.path.join(SITE, "sitemap.xml")
    sm = open(sp, encoding="utf-8").read()
    sm = re.sub(r"<url>\s*<loc>[^<]*/events/[^<]*</loc>.*?</url>\s*", "", sm, flags=re.S)
    for loc in ["/heat-pump-grants-by-council", "/boiler-upgrade-scheme-statistics"]:
        url = BASE + loc
        entry = f"<url><loc>{url}</loc><lastmod>{TODAY.isoformat()}</lastmod><changefreq>monthly</changefreq></url>"
        pat = re.compile(r"<url>\s*<loc>" + re.escape(url) + r"</loc>.*?</url>", re.S)
        sm = pat.sub(lambda m: entry, sm) if pat.search(sm) else sm.replace("</urlset>", entry + "\n</urlset>")
    open(sp, "w", encoding="utf-8").write(sm)
    print("build_data: wrote", len(pages), "pages")


if __name__ == "__main__":
    try:
        main()
    except Exception as ex:  # never break the deploy
        print("build_data failed:", repr(ex), file=sys.stderr)
    sys.exit(0)
