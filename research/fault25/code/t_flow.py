"""Tests 13 BRK2-CBPREM (clean premium on many coins) and 14 BRK2-NETFLOW (small book, new market and new years)."""
from lib import *
import glob
W = coins(); r, fd, O = W["r"], W["f"].fillna(0), {}
def cb(k): x = json.load(open(f"{F}/cb/{k}.json")); s = pd.Series([float(a[4]) for a in x], pd.to_datetime([a[0] for a in x], unit="s")).sort_index(); return s[~s.index.duplicated()][:END - D]
usd = cb("USDT"); C = pd.DataFrame({k: cb(k) for k in (os.path.basename(g)[:-5] for g in glob.glob(f"{F}/cb/*.json")) if k in r.columns}); ix = usd.index[usd.index >= "2021-05-05"]; bn = W["c"].reindex(columns=C.columns).where(W["qv"].reindex(columns=C.columns) > 0)
prem = (C.reindex(ix) / (bn.reindex(ix).mul(usd.reindex(ix), axis=0)) - 1); ok = prem.abs().median() < .01; prem = prem.loc[:, ok].clip(-.03, .03); raw = (C.reindex(ix) / bn.reindex(ix) - 1).loc[:, ok].clip(-.05, .05)
def clue(p): z = p.rolling(7, min_periods=5).mean() - p.rolling(90, min_periods=60).mean(); return (z / p.rolling(90, min_periods=60).std()).clip(-3, 3)
def outcome(rr, h=7, late=1): lp = np.log1p(rr); return lp.rolling(h).sum().shift(-h - late) / (ewv(rr).shift(0) * h ** .5)
K = prem.columns; y = outcome(r[K]).reindex(ix); z = clue(prem); tr = (np.log(W["c"][K]).diff(30)).reindex(ix); live = z.notna() & r[K].reindex(ix).notna()
O["CBPREM PRIMARY"] = panel_link(z, y) | dict(coins=len(K), start=str(z.dropna(how="all").index[0])[:10])
resid = lambda a: a - a.rank(pct=True).mul(0) if a is None else a
zt = pd.DataFrame({k: z[k] - np.polyval(np.polyfit(*pd.concat([tr[k], z[k]], axis=1).dropna().values.T, 1), tr[k]) for k in K if pd.concat([tr[k], z[k]], axis=1).dropna().shape[0] > 200}); O["CBPREM beyond the 30-day trend"] = panel_link(zt, y[zt.columns])
O["CBPREM, premium of a coin against the other coins"] = panel_link(z.sub(z.mean(axis=1), axis=0), y.sub(y.mean(axis=1), axis=0)); O["CBPREM, average premium of all coins on all coins"] = panel_link(z.mul(0).add(z.mean(axis=1), axis=0), y); O["CBPREM, the old faulty measure"] = panel_link(clue(raw), y)
for a, q in (("to 2022", slice(None, "2022")), ("2023 on", slice("2023", None))): O["CBPREM " + a] = panel_link(z[q], y[q])
for h in (1, 3, 14): O[f"CBPREM next {h} days"] = panel_link(z, outcome(r[K], h).reindex(ix))
for lt in (0,): O["CBPREM without the day of delay"] = panel_link(z, outcome(r[K], 7, 0).reindex(ix))
def bk(z, rr, fd, cost, late=1): u = (.10 / 365 ** .5 / ewv(rr)).clip(upper=1.5); w = (z.rolling(5, min_periods=1).mean() * u).shift(late); lv = w.notna() & rr.notna(); return [pool(money(w, rr, cost, fd, k), lv) if w.shape[1] > 2 else money(w, rr, cost, fd, k).where(lv).mean(axis=1).dropna() for k in (0, 1, 2)]
G = bk(z, r[K].reindex(ix), fd[K].reindex(ix), .0015); O["CBPREM money"] = dict(net=sr(G[1]), gross=sr(G[0])["sr"], doubled=sr(G[2])["sr"], mint=mint(*G)); series("BRK2-CBPREM", G[1])
zb = clue((cb("BTC").reindex(ix) / ((1 + b.rets().btc).cumprod().reindex(ix) * usd.reindex(ix)))) if False else None
# 14
def flow(n):
    x = pd.read_csv(f"{F}/{n}_flow.csv"); x["time"] = pd.to_datetime(x.time).dt.tz_localize(None); x = x.set_index("time"); x = x[x.index < END].astype({k: float for k in ("FlowInExNtv", "FlowOutExNtv", "SplyCur", "PriceUSD")}); nf = (x.FlowInExNtv - x.FlowOutExNtv).rolling(7).sum() / x.SplyCur; z = -(nf - nf.rolling(365, min_periods=180).mean().shift(1)) / nf.rolling(365, min_periods=180).std().shift(1); return z.clip(-3, 3), x.PriceUSD.pct_change().clip(-.6, 1)
P = {}
for nm, k, a, e, cost in (("Ethereum 2017 on", "eth", "2017-01-01", "2025-06-30", .0015), ("Bitcoin 2012-2018", "btc", "2012-06-01", "2018-12-31", .0010), ("Bitcoin 2019 on, used", "btc", "2019-01-01", "2025-06-30", .0010)):
    z, q = flow(k); u = (.10 / 365 ** .5 / ewv(q)).clip(upper=1.5); w = (z.rolling(5, min_periods=1).mean() * u).shift(1); Q = [(w.shift(1) * q - k_ * cost * w.shift(1).diff().abs())[a:e].fillna(0) for k_ in (0, 1, 2)]; P[nm] = Q; y = np.log1p(q).rolling(7).sum().shift(-8) / (ewv(q) * 7 ** .5); O["NETFLOW " + nm] = dict(link=panel_link(z[a:e].to_frame("x"), y[a:e].to_frame("x")), net=sr(Q[1]), gross=sr(Q[0])["sr"], doubled=sr(Q[2])["sr"], one_day_later=sr((w.shift(2) * q - cost * w.shift(2).diff().abs())[a:e].fillna(0))["sr"])
two = [pd.concat([P["Ethereum 2017 on"][k], P["Bitcoin 2012-2018"][k]], axis=1, sort=True).mean(axis=1) for k in (0, 1, 2)]; O["NETFLOW PRIMARY both"] = dict(net=sr(two[1]), gross=sr(two[0])["sr"], doubled=sr(two[2])["sr"])
both = [(P["Ethereum 2017 on"][k].add(P["Bitcoin 2019 on, used"][k], fill_value=0) / 2) for k in (0, 1, 2)]; O["NETFLOW beside MINT (Ethereum and Bitcoin, partly used)"] = mint(*both); O["NETFLOW beside MINT, Ethereum alone (new)"] = mint(*P["Ethereum 2017 on"]); series("BRK2-NETFLOW", both[1])
save("flow", O)
