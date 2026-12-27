"""GRAND-1 income book: funding on the largest coins, both legs marked at daily closes, idle money in T-bills. Rule in PREREG.md."""
import numpy as np, pandas as pd, json, sys
R = "/tmp/e8/raw/"; END = pd.Timestamp("2025-07-01")
def load():
    f = pd.read_parquet(R + "income/funding.parquet"); f["d"] = pd.to_datetime(f.t, unit="s").dt.normalize(); f = f[f.d < END]; F = f.groupby(["d", "s"]).f.sum().unstack()
    p = pd.read_parquet(R + "income/perp.parquet"); p["date"] = pd.to_datetime(p.date); p = p[p.date < END]; P = p.pivot(index="date", columns="s", values="c"); V = p.pivot(index="date", columns="s", values="qv")
    c = pd.read_parquet(R + "income/coins.parquet"); c["date"] = pd.to_datetime(c.date); c = c[c.date < END]; S = c.pivot(index="date", columns="s", values="c")
    t = pd.read_csv(R + "t3/dtb3.csv", index_col=0, parse_dates=True).iloc[:, 0]; t = pd.to_numeric(t, errors="coerce").ffill() / 36500
    k = sorted(set(F) & set(P) & set(S)); d = pd.date_range(max(F.index[0], P.index[0]), END - pd.Timedelta(days=1)); return F.reindex(d)[k], P.reindex(d)[k].astype(float), V.reindex(d)[k].astype(float), S.reindex(d)[k].astype(float), t.reindex(d.union(t.index)).ffill().reindex(d)
def book(X, enter=.10, top=30, only=None, fund=1., cost=.0015, use=.75, cap=.10):
    F, P, V, S, t = X; F, P, V, S = (z if only is None else z[only] for z in (F, P, V, S)); ok = P.notna() & S.notna() & ((P / S - 1).abs() < .05); rk = V.rolling(30, min_periods=20).median().where(ok).rank(axis=1, ascending=False); a = (F.fillna(0).rolling(7).mean() * 365 * fund).where(ok); rs, rp = S.pct_change(fill_method=None), P.pct_change(fill_method=None)
    tb = t.values * 365; A, K, OK = a.values, rk.values, ok.values; n, m = A.shape; on = np.zeros((n, m), bool); st = np.zeros(m, bool)
    for i in range(n): st = np.where(st, OK[i] & (A[i] > tb[i]) & (K[i] <= 1.5 * top), OK[i] & (A[i] > max(enter, tb[i])) & (K[i] <= top)); on[i] = st
    cnt = on.sum(1, keepdims=True); W = np.where(on, np.minimum(1 / np.maximum(cnt, 1), cap if only is None else 1 / len(only)), 0.)         # share of the book's money in each pair, decided at close i
    H = np.r_[np.zeros((1, m)), W[:-1]]; turn = np.abs(W - H).sum(1); x = use * (rs.fillna(0).values - rp.fillna(0).values + fund * F.fillna(0).values); bad = ~np.isfinite(x) | (np.abs(x) > .3); x[bad] = 0; g = (H * x).sum(1); idle = 1 - H.sum(1); r = g + idle * t.values - turn * cost * use
    return pd.Series(r, F.index), pd.DataFrame(dict(used=H.sum(1), n=on.sum(1), turn=turn, bad=bad.astype(int).sum(1) * 0 + ((np.abs(np.where(H > 0, x, 0)) > .02)).sum(1)), F.index), pd.Series(t.values, F.index)
def stat(r, t, a=None, b=None):
    r, t = r[a:b], t[a:b]; e = (1 + r).cumprod(); x = r - t; return dict(ret=100 * (e.iloc[-1] ** (365 / len(r)) - 1), tbill=100 * ((1 + t).prod() ** (365 / len(t)) - 1), fall=100 * float((1 - e / np.maximum(e.cummax(), 1)).max()), sharpe_x=float(x.mean() / x.std() * 365 ** .5), vol=100 * r.std() * 365 ** .5)
if __name__ == "__main__":
    X = load(); O = {}; C = dict(main={}, enter5=dict(enter=.05), enter15=dict(enter=.15), top10=dict(top=10), top50=dict(top=50), btceth=dict(only=["BTCUSDT", "ETHUSDT"]), btceth5=dict(only=["BTCUSDT", "ETHUSDT"], enter=.05), half_funding=dict(fund=.5), cost2=dict(cost=.003))
    for k, a in C.items():
        r, i, t = book(X, **a); O[k] = dict(all=stat(r, t, "2020"), years={y: [round(100 * float((1 + r[str(y)]).prod() - 1), 2), round(100 * float((1 + t[str(y)]).prod() - 1), 2)] for y in range(2020, 2026)}, used=float(i.used["2020":].mean()), n=float(i.n["2020":].mean()), turn=float(i.turn["2020":].mean() * 365), jumps=int(i.bad["2020":].sum())); print(k, json.dumps(O[k], default=lambda v: round(float(v), 3)))
        if k == "main": pd.DataFrame(dict(r=r, t=t, used=i.used)).to_parquet("/home/user/w/run/front/income.parquet")
    r, i, t = book(X); w = r.nsmallest(8); print(w)
    json.dump(O, open("/home/user/w/r/research/grand/frontier/income.json", "w"), indent=1, default=float)
