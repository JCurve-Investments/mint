"""Offline check: python3 check.py   (needs numpy and pandas, no network)
Recomputes every claim in claims.json from data/daily_returns.csv. To check the daily returns themselves, rebuild them with scripts/engine.py and scripts/reserves.py, or better, with your own program written from SPEC.md."""
import json, os, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); d = pd.read_csv(f"{H}/data/daily_returns.csv", index_col=0, parse_dates=True); assert d.index.max() < pd.Timestamp("2025-07-01") and d.index.is_unique
def block_error(x, L=91, B=4000):
    x = np.asarray(x); n = len(x); c = np.r_[0, x.cumsum()]; i = np.random.default_rng(1).integers(0, n - L + 1, (B, n // L)); return 36500 * ((c[i + L] - c[i]).sum(1) / (n // L * L)).std()
bad = []
for c in json.load(open(f"{H}/claims.json"))["claims"]:
    x = d.loc[c["from"]:c["to"], c["col"]].dropna(); t = d.tbill.reindex(x.index)
    if "extra" in c["published"]: got = dict(extra=36500 * x.mean()); more = f"error {block_error(x):.2f}"
    else:
        e = np.r_[1, (1 + x).cumprod()]; got = dict(growth=100 * (e[-1] ** (365 / len(x)) - 1), fall=100 * (1 - e / np.maximum.accumulate(e)).max()); more = f"Sharpe {x.mean() / x.std() * 365 ** .5:.2f}, above T-bills {(x - t).mean() / (x - t).std() * 365 ** .5:.2f}"
    ok = all(abs(got[k] - v) <= c["tolerance"][k] for k, v in c["published"].items()); bad += [] if ok else [c["id"]]
    print(c["id"], "within limits" if ok else "OUTSIDE LIMITS", "|", c["text"], "|", ", ".join(f"{k} {got[k]:.2f} (published {v})" for k, v in c["published"].items()), "|", more)
print("Outside limits:", bad or "none", "(C7 is a known mismatch)")
