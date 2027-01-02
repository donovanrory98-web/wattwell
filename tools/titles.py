"""Better titles and descriptions for pages people are already finding. Reads data/titles.json and puts each one on the built page:
<title>, the description, and the title and description that show when the page is shared. Runs late in every deploy, before the addresses
are shortened, so pages here keep their .html. Curlew adds to the file on Mondays from what people typed into Google that week.
{"guides/kennel-prices.html": {"title": "...", "description": "...", "why": "...", "on": "2027-01-04"}}
A title is 60 characters or fewer and a description 155 or fewer. One that's too long, or for a page that isn't there, is left alone and named."""
import html, json, os, re
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(H, "..", "site"); F = os.path.join(H, "..", "data", "titles.json")
rules = json.load(open(F, encoding="utf-8")) if os.path.exists(F) else {}
def put(page, names, words):
    w = html.escape(words, quote=True).replace("&#x27;", "'")
    for n in names:
        k = re.escape(n)
        page = re.sub(r'(<meta[^>]*?content=")[^"]*("[^>]*?(?:name|property)="' + k + r'")', lambda m: m.group(1) + w + m.group(2), page)
        page = re.sub(r'(<meta[^>]*?(?:name|property)="' + k + r'"[^>]*?content=")[^"]*(")', lambda m: m.group(1) + w + m.group(2), page)
    return page
n = 0
for rel, r in rules.items():
    if rel.startswith("_"): continue
    p = os.path.join(ROOT, rel); t, d = r.get("title", ""), r.get("description", "")
    if not os.path.exists(p): print("titles: no page", rel); continue
    if len(t) > 60 or len(d) > 155 or "\u2014" in t + d: print("titles: too long, or a long dash, so left alone:", rel, len(t), len(d)); continue
    s = o = open(p, encoding="utf-8").read()
    if t:
        s = re.sub(r"<title>.*?</title>", lambda m: "<title>" + html.escape(t, quote=False) + "</title>", s, count=1, flags=re.S); s = put(s, ("og:title", "twitter:title"), t)
    if d: s = put(s, ("description", "og:description", "twitter:description"), d)
    if s != o: open(p, "w", encoding="utf-8").write(s); n += 1
print("titles:", n, "pages")
