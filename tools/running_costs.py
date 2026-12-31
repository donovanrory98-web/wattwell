"""The sums behind guides/heat-pump-vs-oil-boiler-running-costs, its calculator and its picture.
The numbers are in data/official/running_costs.json: read the _note there before you change one."""
import json, os
D = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "official", "running_costs.json"), encoding="utf-8"))
OIL, ELEC, MOD, OLD = D["oil_p_litre"], D["elec_p"], D["boiler"]["modern"], D["boiler"]["older"]; KWH, LPG = D["kwh_litre"]["oil"], D["kwh_litre"]["lpg"]
LAST = max(OIL); NOW = OIL[LAST]; YEAR = [v for k, v in OIL.items() if k[:4] == LAST[:4]]; COSY = D["cosy"]
SHIFT = (COSY["cheap"] + COSY["day"]) / 2            # half the heating in the cheap hours, half at the day rate, none from 4pm to 7pm
EFF = (4.0, 3.5, 2.8)


def level(eff, boiler=MOD, elec=ELEC, kwh=KWH):
    """The price of a litre at which the boiler and the heat pump cost the same to run."""
    return elec / eff * kwh * boiler


def oil(litres, p): return litres * p / 100
def pump(litres, eff, boiler=MOD, elec=ELEC): return litres * KWH * boiler / eff * elec / 100


if __name__ == "__main__":
    print("oil now", NOW, "year average", round(sum(YEAR) / len(YEAR), 1), "shifted", round(SHIFT, 2))
    for e in EFF: print(e, "level", round(level(e), 1), "older", round(level(e, OLD), 1), "shifted", round(level(e, elec=SHIFT), 1), "lpg", round(level(e, kwh=LPG), 1), "| 1,500 litres", round(pump(1500, e)), "shifted", round(pump(1500, e, elec=SHIFT)))
    print("1,500 litres of oil", round(oil(1500, NOW)), round(oil(1500, sum(YEAR) / len(YEAR))), round(oil(1500, max(YEAR))), "| 5% VAT back on", round(ELEC * 1.05, 2))
