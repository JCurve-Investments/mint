"""Pre-declared days and starts (minutes after midnight UTC)."""
import json, numpy as np, pandas as pd
g = np.random.default_rng(401); A = pd.date_range("2023-05-17", "2024-03-30", freq="2D"); R = {str(d.date()): [float(g.uniform(15, 705)), float(g.uniform(720, 1320))] for d in A}; P = list(R); own = [x[0] for x in json.load(open("out/book_trades.json")) if "2023-05-17" <= x[0] <= "2024-03-30"]
json.dump(R, open("out/random_starts.json", "w")); H = [1., 361., 721., 1081.]; o = P[0::2] + [d for d in own if d not in P] + P[1::2]; J = [(d, (H if d in R else [1.]) + R.get(d, [])) for d in o]; json.dump(J, open("out/days.json", "w")); print(len(P), len(J))
