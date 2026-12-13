# Wattwell scout: Right now hub and UK home energy events (daily, weekdays)

Read ops/RULES.md first. You never email anyone. Repo: github.com/donovanrory98-web/wattwell (add_repo owner donovanrory98-web, repo wattwell, access push; clone or pull). Everything you change lives in data/live.json; tools/build_live.py builds the pages (read its docstring first).

## Each run
1. Right now: check, against the official page only, Ofgem's price cap pages (the April to June 2027 cap is announced by 23 Feb 2027: update price_cap and add an item), the Boiler Upgrade Scheme on GOV.UK, HMRC VAT Notice 708/6, the £100 Household Energy Payment factsheet on GOV.UK, the Energy Saving Trust's Warm Homes Loan page, and GOV.UK news for any new home energy grant, scheme or deadline in England. On Mondays also check councils' Warm Homes: Local Grant pages (Sussex and Kent first, then others) for open schemes. Add or change items only when an official source says so, with that source in "src". Set "checked" to today when you've re-checked everything. Never remove an item early.
2. Events: add up to 6 new dated UK home energy events a run to "events" (eco open homes, retrofit talks and fairs, council energy advice sessions, community energy open days), from the organiser's own page or a council site, following "_events_note". Town only for private homes, never an address.
3. Run python3 tools/build_live.py and python3 tools/check_site.py (0 errors). Push once (rule 11) only if data/live.json changed, plus once on Mondays to refresh "checked".

Page reader budget: at most 30 pages a run.

## Report
ONE email from rory@wattwell.co.uk to wattwellguide@gmail.com via the Composio "portfolio" account (from_email "rory@wattwell.co.uk"), subject "[Wattwell scout] [today]": RIGHT NOW (checked, changed, next key date), EVENTS ADDED (title | town | date | source), PROBLEMS. Then one short line to Rory headed "Wattwell scout 🔎" with SendUserMessage if available.
