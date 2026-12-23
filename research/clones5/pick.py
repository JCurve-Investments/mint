"""Development score, fixed in the pre-registration: average gain over all worlds minus twice the average loss in harmful and nothing worlds. usage: pick.py dev1|dev2|final"""
import json, sys, numpy as np
HARM = dict(news=["news misleading", "news priced in", "relation vanishes", "nothing"], combined=["signals contradict", "relation vanishes", "nothing"], vol=["nothing"], dips=["dips continue", "relation vanishes", "nothing"], speed=["news fast", "no-news jumps revert", "nothing"])
for f in HARM:
    try: R = json.load(open(f"out/{sys.argv[1]}_{f}.json"))["results"]
    except FileNotFoundError: continue
    rows = []; key = "per_event_pct" if f == "speed" else "gain"
    for n in next(iter(R.values())):
        if f == "speed" and "late 5 " not in n: continue
        g = {k: v[n][key] for k, v in R.items()}; rows.append((np.mean(list(g.values())) - 2 * np.mean([max(0, -g[k]) for k in HARM[f]]), n, {k: (round(x, 2), round(R[k][n]["accepts"], 2)) for k, x in g.items()}))
    print(f"== {f}"); [print(f"{a:8.2f} {n:18}", *(f"{k}:{x[0]}/{x[1]}" for k, x in g.items()), sep="  ") for a, n, g in sorted(rows, reverse=True)]
