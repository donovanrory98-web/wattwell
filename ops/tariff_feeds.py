"""Reads the heat pump tariff prices from the suppliers' own open price feeds, for data/official/tariffs.json. Run it in the Composio sandbox
(this repo's usual shell can't reach the suppliers), then copy the numbers across and change "read", "from" and the product codes.
    python3 tariff_feeds.py 2027-01-01        the day you want prices for: today or tomorrow, the feeds don't go further
British Gas, Good Energy and ScottishPower have no feed: read their pages. Never copy a price from another comparison site."""
import json, re, sys, urllib.request
DAY = sys.argv[1]; REG = "ABCDEFGHJKLMNP"; B = {"oct": "https://api.octopus.energy", "edf": "https://api.edfgb-kraken.energy", "eon": "https://api.eonnext-kraken.energy"}
def get(u): return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (wattwell.co.uk)"}), timeout=60).read())
def newest(base, pattern):
    u, L = f"{base}/v1/products/?is_business=false&page_size=100", []
    while u: d = get(u); L += d["results"]; u = d["next"]
    L = [p for p in L if re.fullmatch(pattern, p["code"]) and not p["available_to"]]; return max(L, key=lambda p: p["available_from"])
def prices(base, code, prefix, r):
    t = f"{base}/v1/products/{code}/electricity-tariffs/{prefix}{code}-{r}/"
    v = {round(x["value_inc_vat"], 4) for x in get(t + "standard-unit-rates/?page_size=60")["results"] if x["valid_from"].startswith(DAY) and x.get("payment_method") != "NON_DIRECT_DEBIT"}
    s = max((x for x in get(t + "standing-charges/?page_size=10")["results"] if x["valid_from"][:10] <= DAY and x.get("payment_method") != "NON_DIRECT_DEBIT"), key=lambda x: x["valid_from"])["value_inc_vat"]
    v = sorted(v); return [v[0], v[1] if len(v) > 1 else v[0], v[-1], s] if v else None
eon = newest(B["eon"], r"NEXT_PUMPED_FIXED_12M_V\d+"); cosy = newest(B["oct"], r"COSY-FIX-12M-[\d-]+"); fix = newest(B["oct"], r"OE-FIX-12M-[\d-]+")
for p in (eon, cosy, fix): print(p["code"], p["available_from"][:10])
out = {"eon": {r: prices(B["eon"], eon["code"], "E-TOU-", r) for r in REG}, "cosy": {r: prices(B["oct"], cosy["code"], "E-1R-", r) for r in REG}, "edf": {r: prices(B["edf"], "EDF_HEAT_PUMP_TRACKER_36M_HH", "E-1R-", r) for r in REG},
       "cosy_variable": {r: prices(B["oct"], "COSY-22-12-08", "E-1R-", r) for r in REG}, "cap": {r: prices(B["oct"], "VAR-22-11-01", "E-1R-", r) for r in REG}}
q = get(f"{B['oct']}/v1/products/{fix['code']}/")["single_register_electricity_tariffs"]; out["fix"] = {r: [q["_" + r]["direct_debit_monthly"][k] for k in ("standard_unit_rate_inc_vat", "standing_charge_inc_vat")] for r in REG}
print(json.dumps(out)); print("EDF's peak is its day price. A blank means that day isn't in the feed yet. The cap's standing charge: use EDF's, which is the cap's own.")
