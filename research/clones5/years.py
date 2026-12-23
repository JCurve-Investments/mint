"""How many years of one market would each clone need to prove a real signal (80% chance, one-sided 5%)? Development seeds, average t over four scored years."""
import json, numpy as np, run5, worlds5 as W
O = {}
for f, kind, names in (("news", "news real", ["N0", "N9"]), ("combined", "signals reinforce", ["C0", "C5"]), ("vol", "volatility known", ["V1", "V5"]), ("dips", "dips rebound", ["D0", "D9"])):
    P = [run5.daily(f, kind, 200, 510080 + i, names) for i in range(4)]
    for n in names: t = np.concatenate([p[n][1] for p in P]).mean(); g = np.concatenate([p[n][0] for p in P]).mean(); O[n] = dict(average_t_4_years=t, gain=g, years_needed=4 * (2.48 / t) ** 2 if t > 0 else None)
json.dump(O, open("out/years.json", "w"), indent=1); print({k: {a: round(b, 2) for a, b in v.items()} for k, v in O.items()})
