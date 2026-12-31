"""The sums behind guides/heat-pump-tariffs, its calculator and its picture.
The prices are in data/official/tariffs.json: read the _note there before you change one."""
import json, os
D = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "official", "tariffs.json"), encoding="utf-8"))
T, REG, MON = D["tariffs"], D["regions"], D["monitor"]; ORDER = ("eon", "cosy", "edf", "fix", "cap"); KWH = 3300
mean = lambda xs: sum(xs) / len(xs)
def rate(k, i, r=None):
    """i: 0 cheap hours, 1 the rest of the day, 2 from 4pm to 7pm, 3 the standing charge. No region gives the average of the 14."""
    return T[k]["rates"][r][i] if r else mean([v[i] for v in T[k]["rates"].values()])
def even(k, r=None):
    """The average price if the heat pump uses the same every hour of the day."""
    n = len(T[k]["hours"]); return (n * rate(k, 0, r) + (21 - n) * rate(k, 1, r) + 3 * rate(k, 2, r)) / 24
def off(k, r=None):
    """The same, but switched off from 4pm to 7pm."""
    n = len(T[k]["hours"]); return (n * rate(k, 0, r) + (21 - n) * rate(k, 1, r)) / 21
def half(k, r=None): return (rate(k, 0, r) + rate(k, 1, r)) / 2     # half in the cheap hours, none from 4pm to 7pm
def year(p, kwh=KWH): return p * kwh / 100
SHARE = (rate("cosy", 1) - rate("eon", 1)) / ((rate("cosy", 1) - rate("cosy", 0)) - (rate("eon", 1) - rate("eon", 0)))    # Cosy beats E.ON Next above this share in its cheap hours, with none at the peak
PEAK = (off("edf") - off("eon")) / ((rate("eon", 2) - off("eon")) - (rate("edf", 2) - off("edf")))                        # EDF beats E.ON Next above this share from 4pm to 7pm
BG = 1 - .5 * 10 / 24                    # British Gas: half price for 10 hours in 24
if __name__ == "__main__":
    for k in ORDER: print(k, [round(rate(k, i), 2) for i in range(4)], "even", round(even(k), 2), round(year(even(k))), "half", round(half(k), 2), round(year(half(k))))
    print("share", round(SHARE, 3), "peak", round(PEAK, 3), "British Gas under", round(even("eon") / BG, 2)); print({REG[r]: [round(even(k, r), 1) for k in ("eon", "cosy", "edf", "cap")] for r in REG}); print("eon cheapest everywhere", all(min(ORDER, key=lambda k: even(k, r)) == "eon" for r in REG))
    print("standing", {k: (round(min(rate(k, 3, r) - rate("cap", 3, r) for r in REG), 1), round(max(rate(k, 3, r) - rate("cap", 3, r) for r in REG), 1)) for k in ORDER})
