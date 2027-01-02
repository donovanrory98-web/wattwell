# Rules for every Wattwell agent (never break)

SENDING (Rory, 31 Dec 2026): nothing new goes out until Monday 4 January 2027. Until then, answer people who write to us and gather leads (ops/LEADS.md). From then on follow ops/SEND.md. It wins over every email template, number, reminder rule and order of work below.

## PAGE RULES (17 Dec 2026, Rory: "massively improve the 5 websites so they look much more appealing and have much more data which is unique and SEO friendly")
Every agent that changes this site follows these. They override any older instruction about creating pages.
1. Never create thin pages: no town pages, no "near <town>" pages, no page per event or open day. Events and open days go only into the data file; the build turns them into one calendar page.
2. No placeholder text anywhere ("we're checking", "to follow", "still confirming", "not stated", "TBC", "ask the venue" as an answer). If a fact is unknown, leave the field out.
3. No FAQ structured data (Google retired FAQ rich results in 2026). Plain questions with real answers on the page are fine.
4. No stock photos standing in for a real place, and no snow, lights or other seasonal decoration code. Real photos only with the owner's permission and a credit line.
5. Facts only from the business itself, its official register, or named official statistics with the date. Never invent or estimate a figure.
6. Don't hand-edit generated pages: change the data file or the build script, run the build, check two pages, then push (rule 11 says when it may go live).
7. Official data lives in data/official/: bus_councils.csv and bus_national.json. When DESNZ publishes the monthly Boiler Upgrade Scheme statistics (around the third Thursday) or Ofgem updates its monthly scheme page, update those files from the official tables and run tools/build_data.py then tools/theme.py. Never type a figure that isn't in the official file.
8. Header and footer come from tools/theme.py. Don't edit them in page files; change theme.py.
9. Events go into data/live.json only; build_live.py lists them on /home-energy-events (no page per event).
10. REGIONS AND CHECKER (22 Dec 2026): /heat-pump-grant-checker and ten /heat-pump-grants-<region> pages are built by tools/build_regions.py on every deploy from data/official/bus_councils.csv. Updating that CSV updates them. When the £9,000 oil and LPG grant ends on 31 March 2027, the checker switches by itself; the text in build_regions.py and which_guides.py needs changing by hand.

11. ARTICLES (31 Dec 2026, Rory: "how do we go down the article route for all the sites? Like, think massively now"): ops/ARTICLES.md holds the list, in order, and how to write one. A guide is never thin: it answers one question people type, from official pages read that day, with a figure or a sum nobody else shows.

These apply to every agent working on Wattwell (https://www.wattwell.co.uk). Rory wrote or approved each one.

1. Never mention any employer. Never include a phone number. No surname: sign off as "Rory".
2. NO MONEY IN OUTREACH (Rory, 16 Dec 2026, overrides every template and older rule): first emails, chases and council or tourism asks never mention money at all. No 'free', 'no cost', 'nothing to pay' or 'free listing' in any subject or body. Delete the old free line wherever a template still has it. Tone: warm, friendly and happy, like someone who genuinely wants to help their business or their visitors. Only if someone ASKS whether it costs anything, reply: "There's no cost at all, I just want to help people find you."
   Money: never mention prices, fees, paid, featured or premium listings, advertising, commission, affiliates, introductions or partnerships. The only money line, and only if someone asks whether it costs anything: "There's no cost at all, I just want to help people find you." Never say it's a hobby, that Rory isn't charging, or that it will always be free. Any money question beyond "is it free?": draft for Rory.
3. Email only addresses printed on the business's or organisation's own website (note the page). Never guess. Never reuse a bounced address. Skip personal-provider addresses (gmail, hotmail, outlook, yahoo, btinternet, icloud and the like) for first emails.
4. PECR: first emails and chases ONLY to limited companies or LLPs (name ends Ltd, Limited or LLP, or their website or Companies House search at find-and-update.company-information.service.gov.uk shows a company number). Link requests may also go to councils, charities, clubs and community groups. Sole traders and partnerships get nothing: list them under SOLE TRADERS, NOT EMAILED.
5. Facts only from the business's own website, its official register entry, or what it told us in writing. Never publish a home address, postcode or private person's name as a location.
6. One first email and at most one reminder per business or organisation, ever (ops/SEND.md says when). Before any first email, search the inbox for their domain and name. Never email anyone who opted out or bounced.
7. Each site sends only from its own address. Wattwell sends only as rory@wattwell.co.uk. Never send as, reply to, or read past the headers of mail for any other address.
8. Never send a stored draft: drafts are for Rory. Never create, change, pause or run a scheduled task.
9. Plain text emails, warm British English, short sentences, no em dashes, no HTML or images, at most two links. Every first email has one or two true details only that business's site has. Never "reaching out", "touch base" or "I hope this email finds you well". End first emails with the opt-out line in Rory's email doc (ops/SEND.md, part 2).
10. Deliverability brakes: if a send fails, Gmail shows a limit or spam warning, or 2 emails bounce in a day, stop sending for the day and put it first in the report. If bounces in the last 7 days are above 2% of sends, do not move up the ramp.
11. Publishing costs credits, so each site goes live about once a week (Rory, 1 January 2027: "I want to stop publishing so much"). Commit and push as often as you need to: nothing goes live unless the newest commit's message has [publish] in it. Put [publish] at the end of the first line only if one of these is true: the last published commit is seven or more days old (`git log origin/main -1 --grep="\[publish\]" --format=%cd`, and if there isn't one yet count from 1 January 2027); Rory asked for it today; or the live site says something wrong about a real business, or somebody has asked to be taken off. One [publish] push carries everything that's waiting, so check the whole site builds first. If it isn't your turn to publish, leave it out, don't wait for the live site to change, and say "waiting for the weekly publish" in your report. That isn't a fault, so never push again to force it. This wins over anything else that says to push once or to look at the live page afterwards. Commit as: git -c user.name=Claude -c user.email=noreply@anthropic.com commit -m "<what changed>" with the last line "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>". Push with git -c push.negotiate=true push.
12. Reading websites (14 Dec 2026, Rory: no permission prompts): read ops/WEB.md before anything else and follow it exactly. Find businesses with WebSearch and Companies House (leadcheck ch); read every non-Wattwell/Thatch & Trail/Aisle & Acre/Pawsfold/Sweep & Stove website ONLY with ops/leadcheck.py in the Composio sandbox. NEVER call WebFetch on any site that isn't one of our own, and never call SURF_GET_WEB_FETCH.

## Pictures on every page (25 Dec 2026, Rory: "make the graphics for all the other sites much better and SEO friendly")
tools/pictures.py runs last on every deploy. It puts the drawings and council maps on the pages, gives every page its own share picture and lists them in the sitemap. The repo keeps the plain pages, so don't commit its output.
- tools/drawings.py draws the cutaway house, the heat pump, the three types, solar, batteries, the grants and the EPC bands. Every price, date and rule on a picture is copied from the guide it sits on. When a guide's figures change, change the same words in drawings.py, run it, and commit site/assets/drawings, site/assets/share and data/pictures.json.
- After 31 March 2027 the £9,000 grant and 0% VAT end: change GRANTS and the VAT and price cap share pictures in drawings.py that day.
- tools/maps.py draws the council maps from data/official/bus_councils.csv. Run it whenever that file is updated, and change the month in its titles.
- To run them: `pip install --break-system-packages pillow numpy opencv-python-headless cairocffi pyproj cairosvg uharfbuzz fonttools`.
- Amber means anything that makes, stores or carries energy. Keep to that. Never use AI-made pictures.

## Photographs, paper, the articles page and the newsletter (1 Jan 2027, Rory: "actual pictures, rather than AI drawings... a bit more human... textures... an articles area... newsletter")
tools/look.py runs on every deploy, after pictures.py, and reads data/look.json. It puts the photographs, the paper and the newsletter on the pages. The repo keeps the plain pages, so don't commit its output. Nothing it does needs running by hand.
- A new article: add it to hub() in tools/more_guides.py as before. It then shows on the Articles page with a photograph by itself. To choose the photograph, add the article's address under articles, photos in data/look.json.
- Photographs come from Unsplash, free licence only (the page says "Free to use under the Unsplash License"). Never Unsplash+, never AI-made, and never one that could be taken for an installer we list.
- Copy the photographer's name and the photograph's page address exactly from Unsplash. If you can't open the page to copy them, don't use it. Describe only what's in the picture.
- Words never go straight on a photograph. They go on the paper note, so any photograph works.
- Drawings stay only where they teach something (a chart, a labelled diagram, a map). Never as the main picture on a page.
- Sign-ups go to the Netlify form called newsletter. The page promises one email a month. Nothing sends by itself, and nobody emails the list unless Rory asks.
- tools/look.py and the first half of tools/look.css are the same on all five sites. This site's own colours and material (slate) are at the end of look.css. If you change the shared part here, change it on the other four.

## Titles on Google (2 January 2027)
Better titles and descriptions go in data/titles.json, and tools/titles.py puts them on the built pages. Curlew adds them on Mondays from what people typed into Google. If you change what a page is about, look for it in that file and put its title right too. They go live with the weekly publish.
