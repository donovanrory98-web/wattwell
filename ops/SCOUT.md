Read the PAGE RULES in ops/RULES.md first (17 Dec 2026): events go into data/live.json only, never a page per event.

# Wattwell scout: Right now hub and UK home energy events (daily, weekdays)

Read ops/RULES.md first. You never email anyone. Repo: github.com/donovanrory98-web/wattwell (add_repo owner donovanrory98-web, repo wattwell, access push; clone or pull). Everything you change lives in data/live.json; tools/build_live.py builds the pages (read its docstring first).

## Each run
1. Right now: check, against the official page only, Ofgem's price cap pages (the April to June 2027 cap is announced by 23 Feb 2027: update price_cap and add an item), the Boiler Upgrade Scheme on GOV.UK, HMRC VAT Notice 708/6, the £100 Household Energy Payment factsheet on GOV.UK, the Energy Saving Trust's Warm Homes Loan page, and GOV.UK news for any new home energy grant, scheme or deadline in England. On Mondays also check councils' Warm Homes: Local Grant pages (Sussex and Kent first, then others) for open schemes. Add or change items only when an official source says so, with that source in "src". Set "checked" to today when you've re-checked everything. Never remove an item early.
2. Events: add up to 6 new dated UK home energy events a run to "events" (eco open homes, retrofit talks and fairs, council energy advice sessions, community energy open days), from the organiser's own page or a council site, following "_events_note". Town only for private homes, never an address.
3. Run python3 tools/build_live.py and python3 tools/check_site.py (0 errors). Push once (rule 11) only if data/live.json changed, plus once on Mondays to refresh "checked".

Page reader budget: at most 30 pages a run.

## Report
ONE email from rory@wattwell.co.uk to wattwellguide@gmail.com via the Composio "portfolio" account (from_email "rory@wattwell.co.uk"), subject "[Wattwell scout] [today]": RIGHT NOW (checked, changed, next key date), EVENTS ADDED (title | town | date | source), PROBLEMS. Then one short line to Rory headed "Wattwell scout 🔎" with SendUserMessage if available.


## Stage 2 every run: fill the LEAD BANK for tomorrow's desk (added Mon 14 Dec 2026)
Rory: "the agents trying to locate leads found nothing, so the ones emailing had to do all the work ... add multiple stages: look for directories, then the site, then the websites." So after your site work, spend the rest of the run filling ops/leads.jsonl, so the desk can send its full number the moment it starts. Target: at least 40 qualified, unsent leads waiting (lines with "status": "ready"); 60 once the ramp passes 30 a day. Read ops/WEB.md first: never WebFetch a business's site.
- Stage A, names: Companies House `ch` for "heat pump", "renewables", "solar", "renewable energy", "air source", WebSearch "MCS certified heat pump installer [town]" and "solar panel installer [town] Ltd" town by town, and installer listings on council and community energy pages.
- Stage B, website: WebSearch "<name> <town>" and take the business's OWN website from the results (not a directory, Facebook or Yell page).
- Stage C, qualify (10 sites per call): `python3 leadcheck.py site <url> ...`. Keep only those that load, print an email on their own site with mx true (note the page), and are a limited company or LLP (Ltd/Limited/LLP name or number on the site, or ACTIVE on Companies House via `ch`/`co` with a matching name and town). Then `text` their key page for two true, specific details the desk can use.
- Stage D, de-duplicate: GMAIL_FETCH_EMAILS on the portfolio account (gmail_tret-talbot) for the domain and name, and check this site's old Gmail if it has one; skip anyone ever contacted, anyone who opted out, and anyone already in ops/leads.jsonl.
- Write one JSON line per lead to ops/leads.jsonl: {"added": "YYYY-MM-DD", "name": "", "type": "", "town": "", "county": "", "website": "", "email": "", "email_page": "", "ltd": "company name and number, and where you saw it", "details": ["", ""], "status": "ready"}.
- Commit and push ops/leads.jsonl at the end of the run. This push is allowed even when nothing in site/, data/ or tools/ changed (ops/ doesn't trigger a Netlify build, so it costs nothing).
- In your report add a line: "Lead bank: N ready (M added today)".


## Stage C2 every run: the COUNCIL BANK
Add at least 25 new council and tourism targets to ops/council_leads.jsonl exactly as ops/COUNCILS.md "COUNCIL BANK" says (addresses printed on their own site only). Keep at least 40 "ready" rows. Report how many you added and how many are ready.
