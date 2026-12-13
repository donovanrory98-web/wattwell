"""Builds Wattwell's "right now" pages from data/live.json.

Runs on every Netlify build (netlify.toml) and can be run by hand:
    python3 tools/build_live.py
It writes:
  site/right-now.html                               grants, deadlines and bill changes, soonest first
  site/guides/energy-price-cap-january-2027.html    running costs at the new cap: heat pump vs gas boiler
  site/guides/household-energy-payment.html         the £100 payment, with Sussex and Kent councils
  site/guides/vat-on-solar-and-heat-pumps-2027.html the 0% VAT deadline
and refreshes the "Right now" strip on the homepage, the nav link and sitemap lastmod.
Every fact lives in data/live.json with its official source; the daily desk updates that file.
Figures marked "estimate" are worked out here from Ofgem's cap rates and are shown with the sums.
Never fails the build: any error is printed and the script exits 0.
"""
import datetime as dt, html, json, os, re, sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SITE = os.path.join(ROOT, "site")
BASE = "https://www.wattwell.co.uk"
E = html.escape


def d(s):
    return dt.date.fromisoformat(s)


def nice(day):
    return f"{day.day} {day:%B %Y}"


def short(day):
    return f"{day.day} {day:%b}"


def shell(path, title, desc, h1, kicker, lede, body, aside, faq, sources, today, crumb):
    """Reuse the boiler-upgrade-scheme page's header, footer and styles."""
    src = open(os.path.join(SITE, "guides", "boiler-upgrade-scheme.html"), encoding="utf-8").read()
    head_end = src.index("<script type=\"application/ld+json\">")
    head = src[:head_end]
    head = re.sub(r"<title>.*?</title>", f"<title>{E(title)}</title>", head)
    head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + E(desc, quote=True), head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E(title, quote=True), head)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + E(desc, quote=True), head)
    url = BASE + path
    head = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + url, head)
    head = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + url, head)
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": h1, "description": desc,
           "datePublished": "2026-12-09", "dateModified": today.isoformat(),
           "author": {"@type": "Organization", "name": "Wattwell"},
           "publisher": {"@type": "Organization", "name": "Wattwell", "logo": {"@type": "ImageObject", "url": BASE + "/icon-512.png"}},
           "mainEntityOfPage": url},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Wattwell", "item": BASE + "/"},
              {"@type": "ListItem", "position": 2, "name": crumb, "item": url}]}]
    if faq:
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}} for q, a in faq]})
    scripts = "".join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace("<", "\\u003c") + "</script>" for x in ld)
    rest = src[head_end:]
    rest = rest[rest.index("</script>", rest.rindex('application/ld+json')) + 9:]
    top = rest[:rest.index("<main")]
    top = top.replace(' aria-current="page"', "")
    foot = rest[rest.index("</main>"):]
    faq_html = ""
    if faq:
        faq_html = "<h2>Common questions</h2><div class=\"faq\">" + "".join(
            f"<details><summary>{E(q)}</summary><p>{a}</p></details>" for q, a in faq) + "</div>"
    src_html = "<div class=\"sources\"><p><b>Sources</b>, checked " + nice(today) + ":</p><ol>" + "".join(
        f'<li><a href="{E(u, quote=True)}" rel="noopener">{E(t)}</a></li>' for t, u in sources) + "</ol></div>"
    main = (f'<main id="main"><div class="wrap"><div class="ahead"><p class="crumb"><a href="/">Wattwell</a> / {E(crumb)}</p>'
            f'<p class="kicker">{E(kicker)}</p><h1>{h1}</h1><p class="lede">{lede}</p>'
            f'<p class="upd">Updated {nice(today)}</p></div>'
            f'<div class="art"><div class="prose">{body}{faq_html}{src_html}</div>{aside}</div></div>\n')
    return head + scripts + rest[:0] + top + main + foot


def days_html(end, today):
    n = (end - today).days
    return f'<span class="dl" data-end="{end.isoformat()}">{n} days left</span>' if n >= 0 else ""


def status(it, today):
    s, e = d(it["start"]), d(it["end"])
    if today < s:
        return "soon", s
    if today <= e:
        return "now", e
    return "gone", e


def right_now(data, today):
    rows = []
    for it in data["items"]:
        st, key = status(it, today)
        if st == "gone":
            continue
        s, e = d(it["start"]), d(it["end"])
        if st == "soon":
            when = f"From {nice(s)}" if s != e else nice(s)
            badge = f'<span class="dl" data-end="{s.isoformat()}">in {(s - today).days} days</span>'
        elif it["kind"] == "ongoing":
            when = f"Open now, to {e:%B %Y}"
            badge = ""
        else:
            when = f"Until {nice(e)}"
            badge = days_html(e, today)
        rows.append((key, f'<li class="lv {it["kind"]}"><p class="when">{E(when)} {badge}</p><h3><a href="{it["link"]}">{E(it["title"])}</a></h3>'
                          f'<p>{E(it["body"])}</p><p class="who">For: {E(it["who"])} · Source: <a href="{E(it["src"][1], quote=True)}" rel="noopener">{E(it["src"][0])}</a></p></li>'))
    rows.sort(key=lambda r: r[0])
    body = ("<p>Everything that changes what heating, solar or a battery costs you this winter, soonest first. "
            "Each line links to the official source, and we check them every weekday.</p>"
            f'<ol class="live">{"".join(r[1] for r in rows)}</ol>'
            '<p class="note">Wattwell gives general information only. Grants and VAT depend on your home, so your installer confirms eligibility when they quote.</p>')
    cap = data["price_cap"]
    aside = ('<aside class="facts" aria-label="Key dates"><h3>Key dates</h3><dl>'
             f'<div><dt>Price cap up {cap["rise_pct"]}%</dt><dd>1 Jan 2027</dd></div>'
             '<div><dt>£100 payment starts</dt><dd>4 Jan 2027</dd></div>'
             '<div><dt>Next cap announced</dt><dd>by 23 Feb 2027</dd></div>'
             '<div><dt>0% VAT and £9,000 grant end</dt><dd>31 Mar 2027</dd></div></dl>'
             f'<p style="font-size:.84rem;margin:14px 0 0">Checked {nice(d(data["checked"]))}</p></aside>')
    faq = [("What home energy grants are available right now?",
            "In England and Wales the Boiler Upgrade Scheme gives £7,500 off an air or ground source heat pump (£9,000 for oil and LPG homes until 31 March 2027). Installing solar, batteries and heat pumps is VAT-free until 31 March 2027, and the Warm Homes Loan Scheme offers cheaper borrowing."),
           ("When does 0% VAT on solar panels end?", "31 March 2027. From 1 April 2027 the installation of qualifying energy-saving materials goes to 5% VAT."),
           ("Is the energy price cap going up in January 2027?", f"Yes. Ofgem’s cap for 1 January to 31 March 2027 is £{cap['typical_dd']:,} a year for a typical household paying by Direct Debit, up {cap['rise_pct']}% from £{cap['typical_dd_before']:,}.")]
    srcs = [(i["title"] + ": " + i["src"][0], i["src"][1]) for i in data["items"]]
    seen, uniq = set(), []
    for t, u in srcs:
        if u not in seen:
            seen.add(u); uniq.append((t, u))
    return shell("/right-now", f"Home Energy Grants & Deadlines Right Now ({today:%B %Y})",
                 "Heat pump grants, 0% VAT on solar, the January 2027 price cap and the £100 energy payment: every deadline for Sussex and Kent homes, checked every weekday.",
                 "Grants, deals and deadlines <em>right now</em>", "Live · Checked every weekday",
                 "What’s open, what’s ending and what’s about to change for home energy in Sussex and Kent.",
                 body, aside, faq, uniq, today, "Right now")


def money(p):
    return f"£{p:,.0f}"


def price_cap(data, today):
    c = data["price_cap"]
    gas_use = 11500  # Ofgem's typical domestic gas consumption, kWh a year
    heat = gas_use * 0.9  # heat delivered by a 90% efficient boiler
    def boiler(gp, sc):
        return gas_use * gp / 100 + sc * 365 / 100
    def hp(scop, ep):
        return heat / scop * ep / 100
    b_now, b_before = boiler(c["gas_p"], c["gas_sc_p"]), boiler(c["gas_p_before"], c["gas_sc_p_before"])
    rows = ""
    for scop in (3.0, 3.5, 4.0):
        h_now, h_before = hp(scop, c["elec_p"]), hp(scop, c["elec_p_before"])
        rows += (f"<tr><td>Heat pump, efficiency (SCOP) {scop:.1f}</td><td>{money(h_before)}</td><td>{money(h_now)}</td>"
                 f"<td>{money(b_now - h_now)} a year</td></tr>")
    gas_up = (c["gas_p"] / c["gas_p_before"] - 1) * 100
    el_up = (c["elec_p"] / c["elec_p_before"] - 1) * 100
    body = (f"<p>From 1 January to 31 March 2027 the cap is <b>£{c['typical_dd']:,}</b> a year for a typical home paying by Direct Debit, "
            f"up {c['rise_pct']}% from £{c['typical_dd_before']:,}. Ofgem’s average unit rates:</p>"
            "<div class=\"tbl\"><table><thead><tr><th></th><th>Oct to Dec 2026</th><th>Jan to Mar 2027</th></tr></thead><tbody>"
            f"<tr><td>Electricity, per kWh</td><td>{c['elec_p_before']}p</td><td>{c['elec_p']}p</td></tr>"
            f"<tr><td>Electricity standing charge, per day</td><td></td><td>{c['elec_sc_p']}p</td></tr>"
            f"<tr><td>Gas, per kWh</td><td>{c['gas_p_before']}p</td><td>{c['gas_p']}p</td></tr>"
            f"<tr><td>Gas standing charge, per day</td><td>{c['gas_sc_p_before']}p</td><td>{c['gas_sc_p']}p</td></tr></tbody></table></div>"
            f"<p>Gas goes up about {gas_up:.0f}% per unit and electricity about {el_up:.0f}%. Because gas rises faster, a heat pump’s running-cost advantage over a gas boiler gets bigger this winter.</p>"
            "<h2>Heat pump or gas boiler: a year’s heating at each cap</h2>"
            f"<p>Our estimate for a home using Ofgem’s typical {gas_use:,} kWh of gas a year in a 90% efficient boiler, which is about {heat:,.0f} kWh of heat. "
            "A heat pump’s seasonal efficiency (SCOP) is how many units of heat it makes from one unit of electricity; well-designed systems usually manage 3 or more.</p>"
            "<div class=\"tbl\"><table><thead><tr><th>Heating</th><th>At Oct to Dec rates</th><th>At Jan to Mar rates</th><th>Saving vs gas, Jan rates</th></tr></thead><tbody>"
            f"<tr><td>Gas boiler, with gas standing charge</td><td>{money(b_before)}</td><td>{money(b_now)}</td><td></td></tr>{rows}</tbody></table></div>"
            "<p class=\"note\">Estimate: each figure is a full year of heating priced at that quarter’s rates, so it shows the gap, not your real bill. "
            "It assumes you drop gas entirely (no gas standing charge) and ignores the electricity standing charge, which you pay either way. Your home’s heat demand and your installer’s design decide the real numbers.</p>"
            "<h2>What it means for solar and batteries</h2>"
            f"<p>Every unit of solar power you use yourself now saves you {c['elec_p']}p instead of {c['elec_p_before']}p, so panels and a battery pay back faster at January’s rates. "
            "Installing them is VAT-free until 31 March 2027.</p>"
            "<h2>What to do this month</h2><ul><li>On a fixed tariff? The cap doesn’t change your rates until the fix ends.</li>"
            "<li>Thinking about a heat pump? Surveys and quotes take weeks, and the £9,000 grant for oil and LPG homes and 0% VAT both end on 31 March 2027.</li>"
            f"<li>Ofgem announces the April to June cap by {nice(d(c['next_announce']))}. We’ll update this page the same day.</li></ul>")
    aside = ('<aside class="facts" aria-label="At a glance"><h3>At a glance</h3><dl>'
             f'<div><dt>Typical bill</dt><dd>£{c["typical_dd"]:,} a year</dd></div>'
             f'<div><dt>Electricity</dt><dd>{c["elec_p"]}p/kWh</dd></div><div><dt>Gas</dt><dd>{c["gas_p"]}p/kWh</dd></div>'
             f'<div><dt>Heat pump saving</dt><dd>about {money(b_now - hp(3.5, c["elec_p"]))} a year at SCOP 3.5 (estimate)</dd></div>'
             '<div><dt>Runs</dt><dd>1 Jan to 31 Mar 2027</dd></div></dl></aside>')
    faq = [("How much is the energy price cap from January 2027?", f"£{c['typical_dd']:,} a year for a typical household paying by Direct Debit, from 1 January to 31 March 2027, up {c['rise_pct']}%."),
           ("What are the January 2027 unit rates?", f"Ofgem’s averages are {c['elec_p']}p per kWh for electricity with a {c['elec_sc_p']}p daily standing charge, and {c['gas_p']}p per kWh for gas with a {c['gas_sc_p']}p daily standing charge."),
           ("Is a heat pump cheaper to run than a gas boiler in 2027?", f"At the January 2027 rates, our estimate is that a heat pump with a seasonal efficiency of 3.5 costs about {money(b_now - hp(3.5, c['elec_p']))} a year less than a 90% efficient gas boiler in a typical home, once you drop the gas standing charge. It depends on your home and the design.")]
    return shell("/guides/energy-price-cap-january-2027", "Energy Price Cap January 2027: Heat Pump vs Gas Costs",
                 f"The price cap rises {c['rise_pct']}% to £{c['typical_dd']:,} from 1 January 2027. New unit rates, and what a year of heating costs with a heat pump vs a gas boiler.",
                 "The January 2027 price cap, <em>and your heating</em>", "Guide · Bills", "What the new rates mean if you’re weighing up a heat pump, solar panels or a battery.",
                 body, aside, faq, c["src"], today, "Energy price cap January 2027")


def hep(data, today):
    cs = data["councils"]
    lists = "".join(f"<h3>{E(k)}</h3><p>{E(', '.join(v))}</p>" for k, v in cs.items())
    body = ("<p>The Household Energy Payment is a one-off £100 towards energy bills for households in England. "
            "It’s paid by your council, not your energy supplier, from 4 January 2027.</p>"
            "<h2>Who gets it</h2><ul><li>Homes in council tax bands A, B, C or D in England.</li>"
            "<li>The property must be your sole or main home on 4 January 2027.</li>"
            "<li>One payment per household, not per person, and not for second homes or empty properties.</li>"
            "<li>Students in eligible student-only homes in bands A to D also qualify.</li></ul>"
            "<h2>How it’s paid</h2><p>Councils can start paying from 4 January 2027. If you pay council tax by Direct Debit it should be paid automatically where your council holds verified bank details; "
            "if not, your council will write to tell you how to get it. The scheme closes at the end of May 2027.</p>"
            "<p class=\"note\">Watch for scams: your council will never ask for your bank details by text or by an unexpected phone call. If in doubt, contact the council directly using the details on its own website.</p>"
            f"<h2>Councils in Sussex and Kent</h2><p>Your district or borough council pays it. Not sure which is yours? Use <a href=\"https://www.gov.uk/find-local-council\" rel=\"noopener\">GOV.UK’s council finder</a>.</p>{lists}"
            "<h2>Bigger savings that last</h2><p>£100 helps this winter. For something that keeps cutting bills, see "
            "<a href=\"/right-now\">every grant and deadline open right now</a>, including £7,500 off a heat pump and 0% VAT on solar until 31 March 2027.</p>")
    aside = ('<aside class="facts" aria-label="At a glance"><h3>At a glance</h3><dl><div><dt>Amount</dt><dd>£100, one-off</dd></div>'
             '<div><dt>Who</dt><dd>Council tax bands A to D, England</dd></div><div><dt>From</dt><dd>4 Jan 2027</dd></div>'
             '<div><dt>Paid by</dt><dd>Your council</dd></div><div><dt>Closes</dt><dd>End of May 2027</dd></div></dl></aside>')
    faq = [("Who gets the £100 energy payment?", "Households in England living in a council tax band A to D property as their sole or main home on 4 January 2027."),
           ("When will the £100 energy payment be paid?", "Councils can start paying from 4 January 2027. If your council already holds verified bank details and confirms you are eligible, you should get it automatically; others are contacted by their council."),
           ("Do I need to apply for the £100 payment?", "Usually not if you pay council tax by Direct Debit. Otherwise your council will tell you what to do. Never give bank details to anyone who contacts you unexpectedly.")]
    return shell("/guides/household-energy-payment", "£100 Household Energy Payment: Sussex & Kent Guide",
                 "Who gets the £100 Household Energy Payment from 4 January 2027, how councils in Sussex and Kent pay it, and how to avoid scams.",
                 "The £100 energy payment, <em>for Sussex and Kent</em>", "Guide · Bills", "Who qualifies, when it arrives and which council pays it.",
                 body, aside, faq, [("GOV.UK: £100 Household Energy Payment factsheet", "https://www.gov.uk/government/news/100-household-energy-payment-factsheet"),
                                    ("GOV.UK: Find your local council", "https://www.gov.uk/find-local-council")], today, "£100 energy payment")


def vat(data, today):
    end = d("2027-03-31")
    n = (end - today).days
    ex = "".join(f"<tr><td>£{p:,}</td><td>£{p:,}</td><td>£{p * 1.05:,.0f}</td><td>£{p * .05:,.0f}</td></tr>" for p in (6000, 10000, 14000))
    body = (f"<p>Installing qualifying energy-saving materials in a home in Great Britain is zero-rated for VAT until <b>31 March 2027</b>, which is {n} days away. "
            "From 1 April 2027 it goes back to the reduced rate of 5%.</p>"
            "<h2>What’s covered</h2><ul><li>Solar panels</li><li>Batteries that store power from your solar panels (fitted with them, or retrofitted)</li>"
            "<li>Air and ground source heat pumps</li><li>Insulation and draught stripping</li></ul>"
            "<p>It applies when an installer supplies and fits them in your home. Buying kit on its own, without installation, doesn’t get the relief in the same way.</p>"
            "<h2>What 5% VAT would add</h2><div class=\"tbl\"><table><thead><tr><th>Job, before VAT</th><th>Fitted by 31 Mar 2027</th><th>Fitted from 1 Apr 2027</th><th>Extra</th></tr></thead>"
            f"<tbody>{ex}</tbody></table></div>"
            "<p class=\"note\">Illustration only: real quotes vary. What counts is when the installation is supplied, so ask your installer how they’ll invoice if work runs close to the deadline.</p>"
            "<h2>Why start in January</h2><p>Surveys, design, quotes and booking usually take weeks, and installers get busy before a deadline. "
            "For heat pumps in homes on oil or LPG, the £9,000 grant also ends on 31 March 2027.</p>"
            "<p>See <a href=\"/right-now\">every grant and deadline open right now</a>.</p>")
    aside = ('<aside class="facts" aria-label="At a glance"><h3>At a glance</h3><dl>'
             f'<div><dt>0% VAT until</dt><dd>31 Mar 2027 {days_html(end, today)}</dd></div><div><dt>Then</dt><dd>5%</dd></div>'
             '<div><dt>Covers</dt><dd>Solar, batteries, heat pumps, insulation</dd></div><div><dt>Rule</dt><dd>HMRC VAT Notice 708/6</dd></div></dl></aside>')
    faq = [("When does 0% VAT on solar panels end?", "31 March 2027. From 1 April 2027 installing solar panels and other energy-saving materials in a home is charged at 5% VAT."),
           ("Are home batteries VAT-free?", "Yes, until 31 March 2027, when installed with solar panels or retrofitted to store power from them."),
           ("Do heat pumps have VAT?", "Installing an air or ground source heat pump in a home is zero-rated until 31 March 2027, then 5%.")]
    return shell("/guides/vat-on-solar-and-heat-pumps-2027", "0% VAT on Solar & Heat Pumps Ends 31 March 2027",
                 "Installing solar panels, batteries and heat pumps is VAT-free until 31 March 2027, then 5%. What's covered, what it adds to a quote, and why to start now.",
                 "0% VAT on solar and heat pumps <em>ends 31 March 2027</em>", "Guide · Deadlines", "What’s covered, what 5% would add, and why January is the time to get quotes.",
                 body, aside, faq, [("HMRC: VAT on energy-saving materials and heating equipment (Notice 708/6)", "https://www.gov.uk/guidance/vat-on-energy-saving-materials-and-heating-equipment-notice-7086"),
                                    ("HMRC: VAT rates for energy-saving materials (VENSAV2083)", "https://www.gov.uk/hmrc-internal-manuals/vat-energy-saving-materials-and-grant-funded-heating-supplies/vensav2083")], today, "0% VAT deadline")


def strip(data, today):
    cards = []
    for it in data["items"]:
        st, key = status(it, today)
        if st == "gone" or it["kind"] == "ongoing":
            continue
        tgt = d(it["start"]) if st == "soon" else d(it["end"])
        lab = "starts" if st == "soon" else "ends"
        if it["kind"] == "saving" and st == "now":
            lab = "open until"
        n = (tgt - today).days
        cards.append((n, f'<a class="rn" href="{it["link"]}"><b class="dl" data-end="{tgt.isoformat()}">{n} days</b><span>{E(it["title"])}</span><small>{lab} {short(tgt)}</small></a>'))
    cards.sort(key=lambda c: c[0])
    return ('<!--live:start--><section class="sec rnow" id="right-now"><div class="wrap"><div class="head"><h2>Right now</h2>'
            f'<p class="lede">What’s changing for home energy this winter. Checked {nice(d(data["checked"]))}.</p></div>'
            f'<div class="rns">{"".join(c[1] for c in cards[:4])}</div><p><a class="btn" href="/right-now">Every grant and deadline</a></p></div></section><!--live:end-->')


CSS = """
/* live:start */
.upd{font-size:.86rem;color:var(--ink-3,#556);margin-top:6px}
ol.live{list-style:none;padding:0;margin:18px 0;display:grid;gap:14px}
ol.live li{background:var(--card);border:1px solid var(--line);border-left:6px solid var(--brick);border-radius:14px;padding:16px 18px}
ol.live li.deadline{border-left-color:#d4542f}ol.live li.saving{border-left-color:#1d4d39}ol.live li.ongoing{border-left-color:#ffc43d}
ol.live h3{margin:4px 0 6px;font-size:1.15rem}ol.live p{margin:0 0 6px}.live .when{font-weight:700;font-size:.9rem}
.live .who{font-size:.85rem;color:var(--ink-3,#556)}
.dl{display:inline-block;background:#ffe9a8;border-radius:999px;padding:1px 10px;font-size:.8rem;font-weight:700;margin-left:6px;font-variant-numeric:tabular-nums}
.rnow .rns{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:14px;margin:18px 0}
.rn{display:flex;flex-direction:column;gap:4px;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px;color:inherit;text-decoration:none}
.rn:hover{border-color:var(--brick)}.rn b.dl{margin:0;align-self:flex-start;font-size:1.05rem}.rn span{font-weight:700;line-height:1.3}.rn small{color:var(--ink-3,#556)}
/* live:end */
"""

JS = ('<script>document.querySelectorAll(".dl[data-end]").forEach(function(e){var t=new Date(e.dataset.end+"T00:00:00"),n=new Date();n.setHours(0,0,0,0);'
      'var k=Math.round((t-n)/864e5);if(k<0){e.hidden=true;return}var s=e.textContent;e.textContent=/^in /.test(s)?"in "+k+" days":k+(/left/.test(s)?" days left":" days")})</script>')


def events(data, today):
    """Home-energy events in Sussex and Kent: hub page plus one page per dated event."""
    out = {}
    evs = sorted([x for x in data.get("events", []) if d(x["end"]) >= today], key=lambda x: x["start"])
    for x in evs:
        ev = {"@context": "https://schema.org", "@type": "Event", "name": x["title"], "startDate": x["start"], "endDate": x["end"],
              "eventStatus": "https://schema.org/EventScheduled", "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
              "location": {"@type": "Place", "name": x["town"], "address": {"@type": "PostalAddress", "addressLocality": x["town"], "addressRegion": x["county"], "addressCountry": "GB"}},
              "organizer": {"@type": "Organization", "name": x["organiser"], "url": x["url"]}, "description": x["text"], "url": BASE + "/events/" + x["id"]}
        body = (f'<p>{E(x["text"])}</p><p><b>When:</b> {E(x["when"])}<br><b>Where:</b> {E(x["town"])}, {E(x["county"])}<br><b>Organised by:</b> {E(x["organiser"])}</p>'
                f'<p><a class="btn" href="{E(x["url"], quote=True)}" rel="noopener">Details and booking from the organiser</a></p>'
                '<p>Thinking about a heat pump or solar? See <a href="/guides/heat-pumps">heat pumps</a> and <a href="/right-now">grants and deadlines right now</a>.</p>'
                '<script type="application/ld+json">' + json.dumps(ev, ensure_ascii=False).replace("<", "\\u003c") + '</script>')
        out[f"events/{x['id']}.html"] = shell(f"/events/{x['id']}", f"{x['title']}, {x['town']} ({short(d(x['start']))}) | Wattwell"[:65],
            f"{x['title']} in {x['town']}: {x['when']}. {x['text']}"[:158], E(x["title"]), "Home energy event", E(x["when"]), body, "", None,
            [(x["organiser"], x["url"])], today, "Events")
    rows = "".join(f'<li><a href="/events/{x["id"]}"><b>{E(x["title"])}</b></a>, {E(x["town"])}: {E(x["when"])}</li>' for x in evs)
    regs = "".join(f'<h3>{E(r["name"])}</h3><p>{E(r["what"])}</p><p><b>Where:</b> {E(r["where"])}. <b>When:</b> {E(r["usually"])}. <b>Run by:</b> {E(r["organiser"])}.</p>' for r in data.get("regulars", []))
    faq = [("What is an eco open home?", "A home whose owners have made energy-saving changes, such as insulation, solar panels or a heat pump, and open it for a few hours so visitors can see it working and ask what it cost and how it went."),
           ("Are these events free?", "The eco open homes and council advice sessions listed here are free, though most ask you to book because places are limited."),
           ("Who gives free energy advice in Sussex?", "Energise Sussex Coast runs a free advice service in East Sussex, and many councils offer advice or grant checks. See <a href=\"/right-now\">grants and deadlines</a>.")]
    body = ((f'<h2>Coming up</h2><ul>{rows}</ul>' if evs else '<h2>Coming up</h2><p>No dated events are published yet for the next few months. We add them every weekday as organisers announce them.</p>')
            + '<h2>Regular events and advice</h2>' + regs
            + '<p>Running a home-energy event in Sussex or Kent? <a href="/for-installers">Tell us about it</a> and we\'ll add it free.</p>')
    out["home-energy-events.html"] = shell("/home-energy-events", "Eco Open Homes & Home Energy Events in Sussex and Kent | Wattwell",
        "Eco open homes, retrofit talks and free energy advice sessions in Sussex and Kent, where you can see heat pumps and solar panels working in real homes.",
        "Eco open homes and home energy events in Sussex and Kent", "Events",
        "The best way to judge a heat pump or solar panels is to see them in a neighbour's home and ask what it was really like. Here are the events where you can.",
        body, "", faq, [(r["src"], r["url"]) for r in data.get("regulars", [])], today, "Events")
    return out


def write(rel, text):
    p = os.path.join(SITE, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    text = text.replace("</body>", JS + "</body>", 1) if JS not in text else text
    open(p, "w", encoding="utf-8").write(text)


def main():
    data = json.load(open(os.path.join(ROOT, "data", "live.json"), encoding="utf-8"))
    today = dt.date.today()
    pages = {"right-now.html": right_now(data, today),
             "guides/energy-price-cap-january-2027.html": price_cap(data, today),
             "guides/household-energy-payment.html": hep(data, today),
             "guides/vat-on-solar-and-heat-pumps-2027.html": vat(data, today)}
    evdir = os.path.join(SITE, "events")
    if os.path.isdir(evdir):
        for f in os.listdir(evdir):
            if f.endswith(".html"): os.remove(os.path.join(evdir, f))
    evpages = events(data, today)
    pages.update(evpages)
    pages["right-now.html"] = pages["right-now.html"].replace('<div class="sources">', '<p>Want to see a heat pump or solar panels working first? See <a href="/home-energy-events">eco open homes and home energy events in Sussex and Kent</a>.</p><div class="sources">', 1)
    for rel, txt in pages.items():
        write(rel, txt)
    # nav link on every page
    for dirpath, _, files in os.walk(SITE):
        for f in files:
            if not f.endswith(".html"):
                continue
            p = os.path.join(dirpath, f)
            s = open(p, encoding="utf-8").read()
            if 'href="/right-now">Right now' not in s and '<a href="/guides/heat-pumps">Heat pumps</a>' in s:
                s = s.replace('<a href="/guides/heat-pumps">Heat pumps</a>', '<a href="/right-now">Right now</a><a href="/guides/heat-pumps">Heat pumps</a>')
                open(p, "w", encoding="utf-8").write(s)
    # homepage strip
    hp = os.path.join(SITE, "index.html")
    s = open(hp, encoding="utf-8").read()
    block = strip(data, today)
    if "<!--live:start-->" in s:
        s = re.sub(r"<!--live:start-->.*?<!--live:end-->", lambda m: block, s, flags=re.S)
    else:
        anchor = '<section class="sec" id="check">'
        s = s.replace(anchor, block + "\n" + anchor, 1)
    if JS not in s:
        s = s.replace("</body>", JS + "</body>", 1)
    open(hp, "w", encoding="utf-8").write(s)
    # css
    cp = os.path.join(SITE, "assets", "site.css")
    c = open(cp, encoding="utf-8").read()
    c = re.sub(r"\n?/\* live:start \*/.*?/\* live:end \*/\n?", "", c, flags=re.S) + CSS
    open(cp, "w", encoding="utf-8").write(c)
    # sitemap
    sp = os.path.join(SITE, "sitemap.xml")
    sm = open(sp, encoding="utf-8").read()
    for loc in ["/home-energy-events"] + ["/" + k[:-5] for k in evpages if k.startswith("events/")] + ["/", "/right-now", "/guides/energy-price-cap-january-2027", "/guides/household-energy-payment", "/guides/vat-on-solar-and-heat-pumps-2027"]:
        url = BASE + loc
        entry = f"<url><loc>{url}</loc><lastmod>{today.isoformat()}</lastmod><changefreq>daily</changefreq></url>"
        pat = re.compile(r"<url>\s*<loc>" + re.escape(url) + r"</loc>.*?</url>", re.S)
        sm = pat.sub(lambda m: entry, sm) if pat.search(sm) else sm.replace("</urlset>", entry + "\n</urlset>")
    open(sp, "w", encoding="utf-8").write(sm)
    print("build_live: wrote", len(pages), "pages for", today)


if __name__ == "__main__":
    try:
        main()
    except Exception as ex:  # never break the deploy
        print("build_live failed:", repr(ex), file=sys.stderr)
    sys.exit(0)
