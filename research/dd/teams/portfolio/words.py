"""Adds the plain-words verdict to each result file (after the results were seen)."""
import json, os
D = os.path.dirname(os.path.abspath(__file__)) + "/results/"
W = {"TREND-BOOK": "It lost 1.3 points a year, nearly all of it trading costs, and lost in 14 of 19 falls. Real trend funds did no better. It does not help.",
"INCOME-BUNDLE": "It added about 2 points a year, not protection: falls barely changed. The streams were picked from these same years, so this is not proof.",
"PUT-SPREAD-ALWAYS": "The worst fall shrank by 1.4 points and the return by about 6 points a year. Holding less MINT is far cheaper.",
"PUT-SPREAD-LARGE": "Buying only while holding a lot costs less but also protects less. Holding less MINT is still far cheaper.",
"COLLAR": "Selling the far gain to pay for the floor gives away the few big rises that MINT lives on. The worst idea of the eight.",
"SPLIT-1-3": "Falls shrink a lot, but almost entirely because less risk is held. At the same return the fall is the same.",
"HAVEN-TREND": "Bonds, yen and dollar trends lost money and only sometimes rose in MINT's falls. It does not help.",
"FUNDING-PARK-X": "Closing the hedged book when funding is low changes almost nothing. MINT's falls do not come from funding."}
for k, t in W.items(): d = json.load(open(D + k + ".json")); d["in_short"] = t; json.dump(d, open(D + k + ".json", "w"), indent=1)
