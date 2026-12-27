"""Stage 2d: auto-deleveraging (short closed against us), base rates of jumps, the chosen rule set (chosen after looking) against version 2 in every scenario, weekend."""
import sys; sys.path.insert(0, "/home/user/mint/research/round4/v2/code"); from s2_dyn import *
O = {}
M0 = load(fund="real"); o = frame(M0, run(M0)[2]).iloc[1:]["2015-10-01":]; P = pd.Series(M0["P"], M0["ix"]); H = pd.Series(M0["Hi"], M0["ix"])
for n in (1, 6, 24, 72, 168):
    r = (P.shift(-n) / P - 1).reindex(o.index); s = (-o.Qnet).clip(lower=0) / o.E
    for nm, k in (("one exchange", .5), ("both", 1.)): z = (100 * k * s * r)[s > .01].dropna(); O.setdefault("short closed against us, coins bare", {})[f"{nm}, {n} h"] = dict(mean=round(float(z.mean()), 2), one_in_100=round(float(z.quantile(.01)), 1), worst=round(float(z.min()), 1), when=str(z.idxmin()))
# auto-deleveraging hits a short that is WINNING: after a fall. Bare from the hour after a fall of 10% or more in a day
fall = (P / P.shift(24) - 1).reindex(o.index) < -.10
for n in (1, 24, 72): r = (P.shift(-n) / P - 1).reindex(o.index); z = (100 * (-o.Qnet).clip(lower=0) / o.E * r)[fall].dropna(); O["short closed against us, coins bare"][f"both, {n} h, only after a fall of 10% in a day ({len(z)} hours)"] = dict(mean=round(float(z.mean()), 2), one_in_100=round(float(z.quantile(.01)), 1), worst=round(float(z.min()), 1))
r24 = [O["short closed against us, coins bare"]]
# base rates
C = pd.read_parquet(f"{RAW}/trend/coins_1h.parquet"); assert C.index.max() < END; C["BTC"] = P.reindex(C.index); B = {}
for nm, n in (("1 hour", 1), ("24 hours", 24), ("7 days", 168)):
    X = (C.rolling(n).max().shift(-n) / C - 1); days = X.notna(); g = X.groupby(X.index.normalize()).max(); N = g.notna().sum()
    B[nm] = {f"+{x:.0%}": dict(bitcoin_days=int((g.BTC >= x).sum()), coin_days=int((g.drop(columns="BTC") >= x).sum().sum()), of_coin_days=int(N.drop("BTC").sum()), of_bitcoin_days=int(N.BTC), separate_coin_events_90d=int(sum(len(np.unique(((g.index[g[c] >= x] - g.index[0]).days) // 90)) for c in g.columns if c != "BTC"))) for x in (.1, .2, .3, .4, .5, .6, .8, 1.)}; B[nm]["largest"] = {c: round(100 * float(g[c].max()), 1) for c in g.columns}
O["base rate, hourly closes 2019 to June 2025"] = B
# scaled to Bitcoin: jump divided by the coin's own daily volatility (20-day half-life, known before), times Bitcoin's volatility of that day
D = C.resample("D").last().pct_change(fill_method=None); v = (D ** 2).ewm(halflife=20, min_periods=20).mean() ** .5; v = v.shift(1); S = {}
for nm, n in (("1 hour", 1), ("24 hours", 24), ("7 days", 168)):
    g = (C.rolling(n).max().shift(-n) / C - 1); g = g.groupby(g.index.normalize()).max(); z = g.div(v).mul(.6 / 365 ** .5).drop(columns="BTC").stack(); S[nm] = {f"+{x:.0%}": round(1e4 * float((z >= x).mean()), 2) for x in (.1, .2, .3, .4, .5, .6, .8)} | {"coin_days": int(len(z))}
O["same, scaled to a market of 60% yearly volatility, per 10,000 coin-days"] = S
A = pd.read_parquet(f"{RAW}/income/coins.parquet"); A["date"] = pd.to_datetime(A.date); A = A[A.date < END]; A = A.sort_values(["s", "date"]); u = A.h / A.o - 1; ok = (A.qv > 1e7) & (u < 20) & (A.groupby("s").cumcount() > 30); O["all Binance coins, day with over $10m traded: high over open"] = {f"+{x:.0%}": [int((u[ok] >= x).sum()), int(ok.sum())] for x in (.2, .3, .4, .5, .6, .8, 1.)}
bt = pd.Series(M0["P"], M0["ix"]); dh = H.rolling(24).max().shift(-24) / P - 1; O["Bitcoin since July 2015: largest rise to the high within"] = {f"{n} h": [round(100 * float((H.rolling(n).max().shift(-n) / P - 1).max()), 1), str((H.rolling(n).max().shift(-n) / P - 1).idxmax())] for n in (1, 24, 72, 168, 336)}
# chosen set
G1 = dict(sellfund=1, rcap=1.6, Clo=.20); O["chosen"] = {"rules": "sell fund shares first; after a failure rebuy only after the refill; coin floor .20", "version 2": table({}), "repaired": table(G1), "version 2, loss when closed (1 h)": losses({}, 1), "repaired, loss when closed (1 h)": losses(G1, 1)}
# weekend: start on Saturday 00:00, fund shares not saleable, no wires until Monday
for nm, k in (("version 2", dict(fundhours=1)), ("repaired", {**G1, "fundhours": 1})):
    x, T, SS = pack(k); w = M["ix"][T].dayofweek == 5; f = {}
    for n in (1, 2): z = [100 * float((shock(M, x, T[w], SS[w], 96, m=steps(n)(g), blk=np.ones(58))[:, 0] >= 0).mean()) for g in GRID]; f[f"{n} jump(s) on the weekend"] = {q: next((round(100 * float(a)) for a, b in zip(GRID, z) if b > p), None) for q, p in (("first_day", 0), ("one_pct", 1), ("ten_pct", 10))}
    O.setdefault("weekend", {})[nm] = f
json.dump(O, open("/home/user/mint/research/round4/v2/out/s2_rest.json", "w"), indent=1, default=float)
for k, v in O.items():
    if k != "chosen": print(k); [print("   ", a, b) for a, b in v.items()]
for a in O["chosen"]["version 2"]: f = lambda z: [z[a][q] for q in ("first_day", "one_pct", "ten_pct", "half")]; print(a, f(O["chosen"]["version 2"]), f(O["chosen"]["repaired"]))
print(O["chosen"]["repaired, loss when closed (1 h)"])
