"""Description only (used history): the learners on MINT's own Bitcoin and gold; the cause meter on Bitcoin and ten coins, state on 30 June 2025."""
from lib import *
import cause
b = pd.read_parquet(f"{RAW}/dd/btc6.parquet").px; b = b[b.index.hour == 0]; b.index = b.index - pd.Timedelta(days=1); b = b[b.index < END].pct_change().dropna(); q = gold_long(); q = q.px[q.dec.eq(True)]; q = q[q.index < END].pct_change().dropna(); print(b.index[0], q.index[0], b.index[-1], q.index[-1])
G = prepare({"BTC": (b, "coin", "coin"), "gold": (q - .015 / 252, "other", "gold")}); L = {k: LEARN[k] for k in ("YEARLY", "SHRUNK", "MIX", "MIX-FORGET", "ROLLBACK")}; D, R = evaluate(G, L); O = {}
for k in L:
    O[k] = {}
    for m, (d, g) in D[k].items(): z = d.values * PP[g] ** .5; j = boot(len(z), 2000); O[k][m] = [float(z.mean()), float(z[j].mean(1).std())]
for g, d in G.items(): X = d["X"][:, 0]; e = (X - X[:, F0:F0 + 1]); y = yr(g); O["setting less frozen " + g] = {f"x{a:.2g}/{h}": [float(np.nanmean(e[:, i]) * y), float(np.nanstd(e[:, i]) * y / np.isfinite(e[:, i]).sum() ** .5)] for i, (a, h) in enumerate(ARMS)}
# cause meter: monthly evidence for "no trend" against "trend of spread 2", CUSUM in nats; mark from good worlds
def meter(r): o = cause.evid(r); return -o[:, :, 4]
def cs(y):
    G_ = 0.; o = []
    for v in y: G_ = max(0, G_ + v); o.append(G_)
    return np.array(o)
W1, W10 = [], []
for k in range(400): z = -cause.one_world(20000 + k, False)[..., 4][12:132]; W1.append(cs(z[:, 0]).max()); W10.append(cs(z.mean(1)).max())
m1, m10 = np.quantile(W1, 1 - .632), np.quantile(W10, 1 - .632); mb = meter(b.values[:, None])[:, 0]; ds = b.index[29::30][:len(mb)]; s = pd.Series(cs(mb[4:]), ds[4:]); O["meter Bitcoin"] = dict(mark=float(m1), by_year={str(y): float(s[s.index.year == y].iloc[-1]) for y in sorted(set(s.index.year))}, evidence_by_year={str(y): float(-pd.Series(mb, ds)[str(y)].sum()) for y in sorted(set(ds.year))})
P_ = {k: v[0].pct_change().dropna() for k, v in panel().items() if v[2] == "coin"}; C = pd.concat({k: v for k, v in P_.items()}, axis=1).dropna(); O["link of ten coins, daily"] = float((C.corr().values.sum() - 10) / 90); print(O["link of ten coins, daily"], C.shape, C.index[0], list(C)); mc = meter(C.values).mean(1); dc = C.index[29::30][:len(mc)]; s = pd.Series(cs(mc[4:]), dc[4:]); O["meter ten coins"] = dict(mark=float(m10), by_year={str(y): float(s[s.index.year == y].iloc[-1]) for y in sorted(set(s.index.year))}, evidence_by_year={str(y): float(-pd.Series(mc, dc)[str(y)].sum()) for y in sorted(set(dc.year))}, coins=list(C))
for k, v in O.items(): print(k, clean(v))
save("mint_description", O)
