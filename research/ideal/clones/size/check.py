"""After the exam, descriptive: (1) recompute the headline with separate plain code; (2) can this training find a sizing lesson that is really there?"""
import json, sys
import numpy as np, pandas as pd
import size as S, run as R
C = json.load(open(f"{S.HERE}/out/clones.json")); ann = 365 ** .5
def hidden(B, clones):
    Q, era, K, *_ = B; o, n, h = (np.zeros(len(era)) for _ in range(3))
    for e in range(K):
        tr = np.arange(K) != e; i = era == e; o[i] = R.team(B, [S.OLD], tr)[1][i]; H, x = R.team(B, clones(e, tr), tr); n[i] = x[i]; h[i] = H[i]
    m = era >= 0; g = lambda j: 100 * (R.sharpe(n[j]) - R.sharpe(o[j])) * o[j].std() * ann; return g(m), [round(g(era == e), 1) for e in range(K)]
out = {}
for a in ("btc", "gold"):           # (1) the P&L of each era rebuilt from holdings alone, trade by trade
    B = R.setup(a); Q, era, K = B[:3]; d = np.flatnonzero(Q["dec"]); L = Q["L"]; e = K - 1; tr = np.arange(K) != e; H, n = R.team(B, np.array(C[a][str(e)]["clones"]), tr); px = np.cumprod(1 + np.nan_to_num(Q["ret"]))
    s = pd.Series(H[d]); r = pd.Series(px[d]).pct_change(); vol = (r.dropna() ** 2).ewm(alpha=1 - S.F.LAM, adjust=False).mean().reindex(s.index) ** .5
    trade = s.diff().abs().fillna(0); fee = trade * (Q["c"][0] + Q["c"][1] * vol); gross = s.shift(1 + L) * r; led = gross - fee.shift(1 + L); idle = pd.Series(H * Q["fund"]).groupby(np.searchsorted(d, np.arange(len(H)), side="right") - 1).sum().reindex(s.index)
    led = led - idle.shift(1 + L); mine = np.zeros(len(H)); mine[d] = led.fillna(0); i = era == e; print(a, "last era total, exam code vs separate code", round(n[i].sum(), 5), round(mine[i].sum(), 5)); out[f"{a}_recount"] = [float(n[i].sum()), float(mine[i].sum())]
for delta in (0.0, .15, .3):        # (2) plant: after a volatility spike, Bitcoin really drifts down by delta daily volatilities a day
    Q0 = S.load("btc"); r = np.log1p(np.nan_to_num(Q0["ret"])); f5 = f60 = r[1:60].var(); y = r.copy()
    for t in range(1, len(r)):
        if t > 60 and f5 > 1.6 ** 2 * f60: y[t] -= delta * f60 ** .5
        f5 = .5 ** (1 / 5) * f5 + (1 - .5 ** (1 / 5)) * r[t] ** 2; f60 = .5 ** (1 / 60) * f60 + (1 - .5 ** (1 / 60)) * r[t] ** 2
    px = 100 * np.exp(y.cumsum()); Q = S.prep("btc", px, px * np.exp(np.sqrt(np.nan_to_num(Q0["pk"], nan=1e-4) * 4 * np.log(2))), px, Q0["dec"], Q0["fund"]) | {"days": Q0["days"]}
    era, K = S.eras(Q); n = S.go(Q, S.sizes(Q, S.OLD))[1]; B = (Q, era, K, np.array([R.sharpe(n[era == e]) for e in range(K)]), np.array([n[era == e].std() * ann for e in range(K)]))
    best = max(((lambda th: hidden(B, lambda e, tr: [th])[0])(np.r_[S.OLD[:4], k, m, S.OLD[6:]]), k, m) for k in (1.4, 1.6, 1.8) for m in (0, .5))
    g = hidden(B, lambda e, tr: [R.search(B, tr, [55, e, k]) for k in range(5)]); print("planted", delta, "hidden-period gain", round(g[0], 2), g[1], "| if told the lesson:", round(best[0], 2), flush=True); out[f"planted_{delta}"] = dict(found=g[0], told=best[0])
json.dump(out, open(f"{S.HERE}/out/check.json", "w"), indent=1)
