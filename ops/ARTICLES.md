# Wattwell: the article plan (31 December 2026)

Rory, 31 Dec 2026: "how do we go down the article route for all the sites? Like, think massively now." The lesson from a rival wine guide: 126 visits a
month became 3,404 in eleven months, and about 70% of them land on two articles. So publish properly researched answers, see which ones Google picks, and build on those.

This is the hardest of the five sites. GOV.UK, the Energy Saving Trust, Which? and the energy companies hold every big search, and we sit at place 80 to 98 for
"boiler upgrade scheme". Don't fight them there. Go for what is new, narrow or local: rules that changed this year, oil and LPG homes, council figures nobody else sets out.

## Published on 31 December 2026
- guides/plug-in-solar: legal since 27 August 2026, so few good pages yet. Rules, cost, renters and flats, how to register.
- guides/9000-heat-pump-grant-oil-lpg: the deadline is for a complete application, not the installation. The budget left, both deadlines, twelve councils with the most oil homes.
- /guides: every guide in one list, in the menu and the footer. New: links from the solar, grant and landlord pages.
- guides/heat-pump-vs-oil-boiler-running-costs: the official oil price each month against the price where a heat pump costs the same, 311 real heat pumps from HeatPumpMonitor's open data, and a calculator (oil and LPG). Numbers in data/official/running_costs.json, sums in tools/running_costs.py.

## Next, in this order (one a week)
| # | Article | Why (what people type) | Read |
|---|---|---|---|
| 1 | kW, kWh and kWp on a solar quote | "kwp meaning", "what does kwp stand for": already shown over 50 times a month at place 80 to 90 | Energy Saving Trust, MCS |
| 2 | Heat pump tariffs compared | "best heat pump tariff uk 2026", "cheapest heat pump tariff" | each supplier's own tariff page, with the date. At least eight |
| 3 | Plug-in solar kits on sale: price, watts, what's in the box | "plug in solar uk price", "uk kit", "lidl", "reviews" | each shop's page + the ENA approved list. Never call one "best" without a reason |
| 4 | The April 2027 price cap: heat pump or gas (Ofgem publishes by 23 February, page live that day) | the January page's searches | Ofgem |
| 5 | Who pays most for spare solar power | "smart export guarantee rates", "tariff comparison", "best export tariff uk" | each supplier's own page, with the date |
| 6 | Heat pump planning and noise rules in England, Wales and Scotland | "heat pump planning permission changes", "noise level", "conservation area" | GOV.UK, gov.wales, gov.scot, MCS 020 |
| 7 | A home battery without solar: the sums | "home battery without solar uk", "10kwh home battery cost uk" | Energy Saving Trust, suppliers' night rates |
| 8 | What happens to the £9,000 grant after 31 March (live by 1 April) | the deadline page's searches | GOV.UK, Ofgem |
| 9 | Landlords: the EPC C exemptions and the £10,000 cap, with worked examples | "landlords epc c requirements 2030", "epc c 2030 landlord targets" | GOV.UK only |
| 10 | Heat pump grants in Scotland | "heat pump grant scotland eligibility" | Home Energy Scotland |
| 11 | Insulation grants open in 2027 | "insulation grants 2027" | GOV.UK, Ofgem |
Every month, the day the grant figures come out: what changed, council by council, on /boiler-upgrade-scheme-statistics. Local papers can use it. Ask for a credit and a link.

## How to write one
1. Read the official page itself that day (Composio sandbox, never WebFetch). Read the guidance as well as the web page: the £9,000 deadline rule was only clear in Ofgem's guidance.
2. Answer the question in the first two sentences. Then the table, then what changes the answer, then what to do next.
3. Say something only we can say: a sum nobody else shows, our council table, a date worked back from a deadline.
4. If two official pages disagree, say so and tell people who to ask.
5. Never recommend a loan, lender or insurer, and never arrange one. Facts about a government loan scheme are fine if they come from GOV.UK.
6. Add it with page() in tools/more_guides.py, add a line in hub() there, a link in tools/theme.py and a drawing or share picture in tools/drawings.py (`python3 tools/drawings.py /guides/<name>` makes just that one).
   If you run tools/which_guides.py, run tools/more_guides.py straight after: it puts the links back.
7. Titles up to 62 characters, descriptions 110 to 160. No long dashes, no filler. Leave out what you can't find.
8. One push a day at most. Netlify charges for each one.

## Checking what works (first Monday of the month)
Search Console, 28 days, by page. In the top 10: add a section and link to it from three more pages. Between 11 and 30: answer the searches it's shown for, in their words. Nothing after 60 days: fold it into a stronger page and redirect.

## Keeping facts right
- The oil price changes every month (GOV.UK updates it in the third week). Add the new month to data/official/running_costs.json, then run tools/more_guides.py and tools/drawings.py for that page. If the build stops with "the opening lines no longer fit", rewrite the opening: the answer has changed.
- The £9,000 page takes the budget left and the month's applications from data/official/bus_national.json. After updating that file run tools/more_guides.py as well as build_data.py.
- 1 April 2027: rewrite the £9,000 page, both VAT lines and the deadline drawing the same day.
- Plug-in solar rules are being reviewed (more than one kit, batteries): open the Energy Saving Trust page on the first Monday of each month.
