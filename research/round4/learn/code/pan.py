"""LEARN part 2: panels and scoring. Everything cut at 30 June 2025."""
from eng import *
import re
STABLE = set('USDC BUSD TUSD PAX USDP USDS USDSB FDUSD DAI SUSD AEUR EURI XUSD USD1 BFUSD EUR GBP AUD BRL TRY RUB UAH NGN ZAR IDRT BIDR BKRW BVND VAI PAXG XAUT WBTC BTC WBETH BETH BNSOL'.split())
ok_ = lambda s: s[:-4] not in STABLE and not (re.search(r'(UP|DOWN|BULL|BEAR)$', s[:-4]) and s[:-4] not in ('JUP', 'SYRUP', 'SUPER'))
def coins():
    """wide tables of o h l c qv; a gap over 5 days or a move over +200% is a cut: return set to 0"""
    d = pd.read_parquet(f"{RAW}/income/coins.parquet"); d["date"] = pd.to_datetime(d.date); d = d[(d.date < END) & d.s.map(ok_)]; assert d.date.max() < END; n = d.groupby("s").size(); d = d[d.s.isin(n[n >= 200].index)]
    T = {k: d.pivot(index="date", columns="s", values=k).astype(float) for k in ("o", "h", "l", "c", "qv")}; ix = pd.date_range(T["c"].index[0], "2025-06-30"); T = {k: v.reindex(ix) for k, v in T.items()}; c = T["c"]; r = c / c.ffill(limit=5).shift(1) - 1; r = r.where(r < 2, 0.).where(c.notna()); r = r.clip(lower=-.95); r[c.notna() & r.isna()] = 0.; T["r"] = r; return T
def others(kinds):
    y = pd.read_parquet(f"{RAW}/tech1/yahoo.parquet", columns=["date", "adj", "c", "v", "m", "kind"]); y["date"] = pd.to_datetime(y.date); y = y[(y.date < END) & y.kind.isin(kinds) & ~y.m.str.contains("BTC|ETH-|TRY", regex=True)]; y = y[~y.duplicated(["date", "m"])]; a = y.pivot(index="date", columns="m", values="adj").astype(float).where(lambda x: x > 0); a = a[a.index.dayofweek < 5]; r = a / a.ffill(limit=5).shift(1) - 1; r = r.where(r.abs() < .4, 0.).where(a.notna()); q = (y.assign(q=y.c * y.v).pivot(index="date", columns="m", values="q")).reindex(a.index); n = a.notna().sum(); k = n[n > 1500].index
    assert a.index.max() < END; return dict(r=r[k], qv=q[k], c=a[k])
def halves(cols): c = sorted(cols); return c[::2], c[1::2]
def vol(R, half=20):
    return R.fillna(0).pow(2).where(R.notna()).ewm(halflife=half, min_periods=20, ignore_na=True).mean() ** .5
def eq(a, b, ppy, target=.10, L=91, B=3000, seed=5):
    """difference a less b, points a year at equal swing (10%), with block error"""
    a, b = np.asarray(a, float), np.asarray(b, float); sa, sb = a.std(), b.std(); t = target / ppy ** .5
    if sa < 1e-12 and sb < 1e-12: return dict(d=0., se=0., p=1.)
    d = (a / sa * t if sa > 1e-12 else 0 * a) - (b / sb * t if sb > 1e-12 else 0 * b); Lx = max(int(L * ppy / 365), 5); n = len(d); C = np.r_[0, np.cumsum(d)]; g = np.random.default_rng(seed); i = g.integers(0, n - Lx + 1, (B, max(n // Lx, 1))); m = (C[i + Lx] - C[i]).mean(1) / Lx; se = 100 * ppy * m.std(); v = 100 * ppy * d.mean()
    from math import erf
    return dict(d=v, se=se, p=.5 * (1 - erf(v / max(se, 1e-9) / 2 ** .5)))
sh = lambda x, ppy: float(np.mean(x) / max(np.std(x), 1e-12) * ppy ** .5)
def fmt(o): return f"{o['d']:+.2f} ({o['se']:.2f}) p {o['p']:.3f}"
def join(a, b):
    """half and half of two separate groups (treated as linked .0)"""
    from math import erf
    d, se = (a["d"] + b["d"]) / 2, (a["se"] ** 2 + b["se"] ** 2) ** .5 / 2; return dict(d=d, se=se, p=.5 * (1 - erf(d / max(se, 1e-9) / 2 ** .5)))
