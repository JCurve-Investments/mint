"""C2: FG-XFUND, the frozen rule of FINAL-109, on Hyperliquid and KuCoin (PREREG_TRACK3.md). usage: c2.py kc hl"""
from c1 import *; import scipy.stats as st
RW = "/tmp/e8/raw"; IX = pd.date_range("2020-01-01", "2025-06-30"); t3 = pd.read_csv(f"{RW}/t3/dtb3.csv"); T = pd.Series(pd.to_numeric(t3.iloc[:, 1], errors="coerce").values / 36500, pd.to_datetime(t3.iloc[:, 0])).ffill().reindex(IX, method="ffill")
def dayfund(d): d = d.drop_duplicates(["s", "t"]); day = pd.to_datetime(d.t - 60, unit="s").dt.floor("D"); return d.groupby([day, d.s]).f.sum().unstack().reindex(IX)
bf = pd.read_parquet(f"{RW}/income/funding.parquet"); BF = dayfund(bf[bf.s.str.endswith("USDT")]); BF.columns = [c[:-4] for c in BF]
bp = pd.read_parquet(f"{RW}/income/perp.parquet"); bp["date"] = pd.to_datetime(bp.date); bp = bp[bp.s.str.endswith("USDT")].drop_duplicates(["s", "date"]).pivot(index="date", columns="s", values="c").reindex(IX); BP = bp.rename(columns=lambda c: c[:-4])
def venue(v):
    f = pd.read_parquet(f"{T3}/{v}/fund.parquet"); p = pd.read_parquet(f"{T3}/{v}/px.parquet").drop_duplicates(["s", "t"]); d = pd.to_datetime(p.t, unit="s").dt.floor("D"); assert d.max() < END and pd.to_datetime(f.t, unit="s").max() < END
    return dayfund(f), p.assign(d=d).pivot(index="d", columns="s", values="c").reindex(IX), p.assign(d=d).pivot(index="d", columns="s", values="usd").reindex(IX).fillna(0)
END = pd.Timestamp("2025-07-01")
def run(D, lim=5e5, hi=.1, lo=.02, look=7, late=0, skip=()):
    """One row per day and coin in the market: funding received, price gap, opening or closing, all on one unit each side."""
    F, P, V = D; med = V.rolling(30, min_periods=20).median().shift(1); R_, L = [], []
    for c in sorted(set(F) & set(BF) & set(BP) & set(P)):
        if c in skip: continue
        z = pd.DataFrame(dict(u=BF[c], d=F[c], rp=(BP[c].pct_change(fill_method=None) - P[c].pct_change(fill_method=None)).clip(-.2, .2), m=med[c])).dropna(subset=["u", "d"])
        if len(z) < 60: continue
        gap = z.u - z.d; q = gap.rolling(look).mean().values * 365; s = 0; S = np.zeros(len(z))
        for i, (x, m) in enumerate(zip(q, z.m.values)):
            if x == x:
                if s and (abs(x) < lo or x * s < 0): s = 0
                elif not s and abs(x) > hi and m >= lim: s = int(np.sign(x))
            S[i] = s
        p = pd.Series(S, z.index).shift(1 + late).fillna(0); tr = p.diff().abs().fillna(p.abs()); e = (p != p.shift()).cumsum(); w = pd.DataFrame(dict(c=c, fund=p * gap, px=-p * z.rp.fillna(0), tr=tr, on=(p != 0) * 1., bill=(p != 0) * T.reindex(p.index), e=e, p=p)); R_.append(w)
        g = w[w.p != 0].groupby("e").agg(fund=("fund", "sum"), px=("px", "sum"), bill=("bill", "sum"), n=("on", "size")); g["t"] = w[w.p != 0].reset_index().groupby("e").first().iloc[:, 0]; g["c"] = c; L.append(g)
    return pd.concat(R_), pd.concat(L)
def tq(x, t):
    x = np.asarray(x, float); q = pd.PeriodIndex(t, freq="Q"); e = pd.Series(x - x.mean()).groupby(np.asarray(q.astype(str))).sum(); n = len(e); se = (e ** 2).sum() ** .5 * (n / max(n - 1, 1)) ** .5 / len(x); return dict(mean=100 * x.mean(), se=100 * se, n=len(x), quarters=n, p=float(st.t.sf(x.mean() / se, max(n - 1, 1))))
def net(L, cost, bill): return L.fund + L.px - 2 * cost - bill * L.bill
def book(R_, cost, bill, start):
    y = R_.fund + R_.px - cost * R_.tr - bill * R_.bill; d = y.groupby(level=0).sum(); n = R_.on.groupby(level=0).sum(); return (d * np.minimum(.2, 1 / n.clip(lower=1))).reindex(pd.date_range(start, "2025-06-26")).fillna(0), n
M = real(); B0 = account(M, mint(M)); c0 = rf(M); O = {}
if __name__ == "__main__":
    for v in sys.argv[1:]:
        D = venue(v); R0, L0 = run(D); o = O[v] = dict(coins=int(R0.c.nunique()), traded=int(L0.c.nunique()), funding_part=tq(L0.fund, L0.t), price_part=tq(L0.px, L0.t), mean_days=float(L0.n.mean()))
        for b in (.4, 1., 2., 0.):
            for k in (.0015, .003): o[f"bill {b} cost {k}"] = tq(net(L0, k, b), L0.t)
        for nm, kw in (("one day late", dict(late=1)), ("above $5m", dict(lim=5e6)), ("in at 5%", dict(hi=.05)), ("in at 20%", dict(hi=.2)), ("look 3", dict(look=3)), ("look 14", dict(look=14))): l = run(D, **kw)[1]; o[nm] = tq(net(l, .0015, 1.), l.t)
        n1 = net(L0, .0015, 1.); best = n1.groupby(L0.c).sum().nlargest(3).index; z = ~L0.c.isin(best); o["best three coins"] = list(best); o["without them"] = tq(n1[z], L0.t[z]); y = L0.t.dt.year; o["by_year"] = {int(q): [100 * float(n1[y == q].mean()), int((y == q).sum())] for q in sorted(y.unique())}
        start = L0.t.min()
        for b in (.4, 1., 2.):
            for k in (.0015, .003):
                x, n = book(R0, k, b, start); m = B0.reindex(x.index); w = .2; f = fair(m + w * x, m, c0.reindex(x.index), B=1000); o[f"book bill {b} cost {k}"] = dict(pct_a_year=float(36500 * x.mean()), sharpe=float(x.mean() / x.std() * 365 ** .5), worst_fall=100 * float(mdd(x)), link=float(x.corr(m)), open=float(n.mean()), gain_20pct=f["equal_vol_gain_pts"], gain_se=f["equal_vol_se"], start=str(start)[:10])
                if b == 1. and k == .0015: x.to_csv(f"{OUT}/xfund_{v}.csv")
        print(v); [print("  ", a, json.dumps(clean({"v": b}))[6:-1]) for a, b in o.items()]
    if len(O) == 2:
        for b in (.4, 1., 2.):
            z = [O[v][f"bill {b} cost 0.0015"] for v in sys.argv[1:]]; w = np.array([1 / q["se"] ** 2 for q in z]); m = (w * [q["mean"] for q in z]).sum() / w.sum(); s = w.sum() ** -.5; O[f"pooled bill {b}"] = dict(mean=m, se=s, p=float(st.norm.sf(m / s))); print("pooled", b, O[f"pooled bill {b}"])
    json.dump(clean(O), open(f"{OUT}/c2.json", "w"), indent=1)
