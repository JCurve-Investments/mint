"""Option selling: costs, listed funds with real costs, fear-index roll. usage: f4.py cost funds roll buy prem"""
from common import *
import opt as OP
def yjr(s): return yj(f"/tmp/work/risk/y_{s}.json")
def cost():
    """What takers paid on Deribit (trade price minus exchange mark, signed), one-day and one-month at-the-money and wing options, by coin and by calm or stormy day (day's hourly volatility above its median / top tenth)."""
    import spread as SP; O = {}
    for A in ("ETH", "BTC"):
        try: x = SP.tape(A)
        except Exception as e: O[A] = str(e)[:100]; continue
        x = x[(x.h > 1) & (x.iv > 0)]; m = x.K / x.index_price - 1; otm = np.where(x.cp == "C", m, -m); T = x.h / 8760; s = x.iv / 100 * np.sqrt(T); d1 = np.log(x.index_price / x.K) / s + s / 2; vega = norm_pdf(d1) * np.sqrt(T) / 100; c = np.where(x.direction == "buy", 1, -1) * (x.price - x.mark_price); day = pd.to_datetime(x.timestamp // 86400000, unit="D"); v = coin(A).v; v = v[v.index >= day.min()]; hi, top = v.median(), v.quantile(.9); vd = v.reindex(day).values
        for nm, k in {"one day, at the money": (x.h.between(20, 33)) & (m.abs() < .015), "one day, 7-13% out": (x.h.between(20, 33)) & (otm > .07) & (otm < .13), "one month, at the money": x.h.between(480, 960) & (m.abs() < .04), "one month, 15-35% out": x.h.between(480, 960) & (otm > .15) & (otm < .35)}.items():
            R = {}
            for w, q in dict(calm=vd <= hi, stormy=vd > hi, stormiest_tenth=vd > top).items(): j = k.values & q; dm = pd.Series(c[j]).groupby(day[j]).mean(); vp = pd.Series(np.clip((c / vega)[j], -20, 20)); R[w] = dict(n=int(j.sum()), days=len(dm), pct_of_coin=100 * float(c[j].mean()), se=100 * float(dm.std() / max(len(dm), 1) ** .5), vol_points=float(vp.mean()))
            O[f"{A} {nm}"] = R
    B_ = {}
    for A in OP.VP:                                                  # break-even of the one-day covered sale: free result / cost
        x = OP.day_book(A); on = x.iv / OP.gate(A, x) > 1; g = (x.r + x.fee)[on]; B_[A] = dict(trades=int(on.sum()), before_cost_pct=100 * float(g.mean()), se=100 * float(g.std() / len(g) ** .5), measured_cost_pct=100 * float(x.fee[on].mean()), break_even_multiple=float(g.mean() / x.fee[on].mean()), by_year={int(y): [round(100 * float(q.mean()), 3), len(q)] for y, q in g.groupby(g.index.year)}, since_2023=[100 * float(g["2023":].mean()), 100 * float(g["2023":].std() / len(g["2023":]) ** .5), 100 * float(x.fee[on]["2023":].mean())])
    sv("cost", dict(measured=O, break_even=B_))
def norm_pdf(z): return np.exp(-np.asarray(z) ** 2 / 2) / (2 * np.pi) ** .5
PAIR = dict(GLDI="GLD", SLVO="SLV", USOI="USO", XYLD="SPY", PBP="SPY", QYLD="QQQ", TLTW="TLT", HYGW="HYG")
def hedge(f, u, n=120, cm=1., side=1, extra=None):
    """Fund minus past beta times what it is written on (beta from the last n sessions, on two-day sums so stale closes do not matter, two sessions old), .03% a side on the hedge; result above cash is not needed: the short hedge earns the bill rate, which is credited on 1 - beta."""
    a, c = np.expm1(f.r), np.expm1(u.r).reindex(f.index).fillna(0); a2, c2 = a.rolling(2).sum(), c.rolling(2).sum(); be = (a2.rolling(n, min_periods=60).cov(c2) / c2.rolling(n, min_periods=60).var()).shift(2); bill = pd.read_csv(f"{RAW}/t3/dtb3.csv", index_col=0, parse_dates=True).iloc[:, 0]; bill = pd.to_numeric(bill, errors="coerce").ffill().reindex(f.index, method="ffill").fillna(0) / 25200; return (a - bill - be * (c - bill) - be.diff().abs().fillna(0) * .0003 * cm).dropna()
def desc(s, ppy=252): m = s.groupby(s.index.to_period("M")).sum(); q = res.sr(s, ppy); e = s.cumsum(); return dict(first=str(s.index[0])[:10], pct_a_year=100 * ppy * float(s.mean()), se=100 * ppy * mean_se(s, 60)["se"], sr=q["sr"], sr_se=q["se"], p=q["p"], worst_month=100 * float(m.min()), worst_month_date=str(m.idxmin()), worst_fall=100 * float((e - e.cummax()).min()), march_2020=100 * float(m.get(pd.Period("2020-03"), np.nan)), sr_to_mid=b.sharpe(s[:len(s) // 2], ppy), sr_from_mid=b.sharpe(s[len(s) // 2:], ppy))
def cal(s): return s.reindex(pd.date_range(s.index[0], "2025-06-30")).fillna(0)
def funds():
    O, S = {}, {}
    U = {m: anymkt(m) for m in ("GLD", "SLV", "USO", "SPY", "QQQ", "TLT", "HYG")}
    for f, u in PAIR.items(): S[f] = hedge(yjr(f), U[u]); O[f] = desc(S[f])
    j = json.load(open("/tmp/work/risk/y_%5EPUT.json"))["chart"]["result"][0]; q = pd.Series(j["indicators"]["quote"][0]["close"], pd.to_datetime(j["timestamp"], unit="s", utc=True).tz_convert("America/New_York").tz_localize(None).normalize()).dropna(); q = q[~q.index.duplicated()]; pu = pd.DataFrame(dict(r=np.log(q).diff())).dropna(); S["PUT"] = hedge(pu, U["SPY"]); O["PUT index"] = desc(S["PUT"])
    pd.DataFrame(S).to_parquet(f"{R_}/funds.parquet"); X = pd.DataFrame({k: v / v.std() for k, v in S.items()}); O["all nine, equal risk"] = desc(X.mean(axis=1).dropna() * .01); O["gold, silver, oil, bonds"] = desc(X[["GLDI", "SLVO", "USOI", "TLTW"]].mean(axis=1).dropna() * .01); O["links"] = {k: float(X[k].corr(X["PUT"])) for k in X}; sv("funds", O)
def roll():
    """Short fear-index roll. (ii) constant 30-day future rebuilt from the 30-day and 3-month index, scale checked on VIXY from 2011."""
    v, w = implied("SPY"), pd.read_csv(f"{VR}/iv/VXVCLS.csv", index_col=0, parse_dates=True).iloc[:, 0]; w = pd.to_numeric(w, errors="coerce").dropna() / 100; w = w[w.index < END]
    y3 = yj("/tmp/work/risk/y_%5EVIX3M.json").c / 100 if w.index.min() > pd.Timestamp("2006-12-01") else w; w = w.combine_first(y3); X = pd.DataFrame(dict(v=v, w=w)).dropna(); F = lambda t: np.sqrt(((X.w ** 2 * 93 * 1.0 * np.minimum(1, (30 + t) / 93)) - X.v ** 2 * 0) / 93)
    # forward volatility: 30 days starting in t days, total variance linear between 30 and 93 days
    tv = lambda t: np.where(t <= 30, X.v ** 2 * t, X.v ** 2 * 30 + (X.w ** 2 * 93 - X.v ** 2 * 30) * (t - 30) / 63); f = lambda s: pd.Series(np.sqrt(np.maximum(tv(s + 30) - tv(s), 1e-8) / 30), X.index); a = f(30); g = f(30 - 1.45); syn = (g / a.shift(1) - 1).dropna(); R = {}
    vy = np.expm1(yjr("VIXY").r); j = syn.index.intersection(vy.index); R["check_on_2011_2025"] = dict(link=float(syn[j].corr(vy[j])), link_weekly=float(syn[j].rolling(5).sum().corr(vy[j].rolling(5).sum())), slope=float(np.polyfit(syn[j], vy[j], 1)[0]), yearly_mean_rebuilt=252 * 100 * float(syn[j].mean()), yearly_mean_fund=252 * 100 * float(vy[j].mean()))
    sl = R["check_on_2011_2025"]["slope"]; gap = float((vy[j] - sl * syn[j]).mean()); spy = np.expm1(mkt("SPY").r); con = (X.v / X.w < 1).astype(float)
    def short(x, cm=1., lag=2, always=False, borrow=.03): sd = x.rolling(60, min_periods=40).std().shift(1) * 252 ** .5; h = ((.1 / sd).clip(upper=.3) * (1 if always else con.reindex(x.index).ffill(limit=2))).shift(lag).fillna(0); return -h * x - h.diff().abs().fillna(0) * .001 * cm - h * borrow / 252
    def beyond(s): c = spy.reindex(s.index).fillna(0); be = (s.rolling(250, min_periods=60).cov(c) / c.rolling(250, min_periods=60).var()).shift(2).fillna(0); return s - be * c - be.diff().abs().fillna(0) * .0003
    A = short(sl * syn + gap); A0 = short(sl * syn); old = A[:"2010-12-31"].iloc[42:]; R["rebuilt 2006-2010, short in calm curve"] = desc(old); R["same, share part removed"] = desc(beyond(old)); R["rebuilt 2006-2010 without the roll gap measured later"] = desc(A0[:"2010-12-31"].iloc[42:]); R["same on 2011-2025 rebuilt"] = desc(A["2011":]); R["2011-2025 fund VIXY, short"] = desc(short(vy)); R["2011-2025 fund VIXY, share part removed"] = desc(beyond(short(vy)))
    vm = np.expm1(yjr("VIXM").r); R["mid-term fund VIXM, short"] = desc(short(vm)); R["mid-term, share part removed"] = desc(beyond(short(vm))); sx = np.expm1(yjr("SVXY").r); R["SVXY worst days"] = {str(k)[:10]: round(100 * v_, 1) for k, v_ in sx.nsmallest(3).items()}; L = lambda x, cm=1.: (lambda h: h * x - h.diff().abs().fillna(0) * .0005 * cm)(((.1 / (x.rolling(60, min_periods=40).std().shift(1) * 252 ** .5)).clip(upper=.6) * con.reindex(x.index).ffill(limit=2)).shift(2).fillna(0)); R["SVXY held in calm curve, real costs"] = desc(L(sx)); R["SVXY, share part removed"] = desc(beyond(L(sx)))
    c = {"new": beyond(old), "fund": beyond(L(sx))}; J = pd.concat([c["new"], c["fund"]["2011":]]); R["share part removed, both, 2006-2025"] = desc(J); full_ = pd.concat([old, L(sx)]); R["share part kept, both, 2006-2025"] = desc(full_); L2 = L(sx, 2.); J.to_frame("r").to_parquet(f"{R_}/roll.parquet"); x = cal(beyond(L(sx))); r = res.judge(cal(beyond(L(sx, 0.))), x, cal(beyond(L2)), late=x.shift(1).fillna(0)); r.pop("account").to_frame("r").to_parquet(f"{R_}/acc_VIX-ROLL.parquet"); R["account"] = r; sv("roll", R)
def buy():
    """VO-EWMA on real traded one-day prices: buy the pair when the forecast is above the option's own volatility; forecast from 6 to 480 hours against a slow 20-day average."""
    O, Q = {}, {}
    for A in OP.VP:
        x = OP.day_book(A, 0, 1); g1 = OP.gate(A, x); s = np.sqrt(ewma(coin(A)) * 365); s = s.reindex(x.index - 2 * D); s.index = x.index; a, c = (g1 > x.iv), (s > x.iv); k = g1.notna() & s.notna(); a, c, r = a[k], c[k], x.r[k]; Q[A] = pd.DataFrame(dict(new=r * a, old=r * c, every=r)); O[A] = dict(days=int(k.sum()), bought_new=int(a.sum()), bought_old=int(c.sum()), per_trade_new=[100 * float(r[a].mean()), 100 * float(r[a].std() / a.sum() ** .5)], per_trade_old=[100 * float(r[c].mean()), 100 * float(r[c].std() / c.sum() ** .5)], per_trade_every=[100 * float(r.mean()), 100 * float(r.std() / len(r) ** .5)], before_cost_new=100 * float((r + x.fee[k])[a].mean()))
    Z = pd.concat(Q, axis=1); f = lambda s: (lambda e: dict(pct_a_year=36500 * e["gain"], se=36500 * e["se"], hi=36500 * (e["gain"] + 1.645 * e["se"]), lo=36500 * (e["gain"] - 1.645 * e["se"]), p=e["p"]))(mean_se(s.dropna(), 30)); w = lambda c: pd.concat([Z[A][c] for A in Q], axis=1).mean(axis=1); O["new gate, a year"] = f(w("new")); O["old gate, a year"] = f(w("old")); O["every day"] = f(w("every")); O["new minus old"] = f(w("new") - w("old")); O["by coin, new minus old"] = {A: f(Z[A]["new"] - Z[A]["old"]) for A in Q}; O["halves"] = [f((w("new") - w("old"))[:"2022-09"]), f((w("new") - w("old"))["2022-10":])]
    s = cal(w("new")); g0 = cal(pd.concat([Q[A].new + (OP.day_book(A, 0, 1).fee.reindex(Q[A].index) * (Q[A].new != 0)) for A in Q], axis=1).mean(axis=1)); r = res.judge(g0, s, 2 * s - g0, late=s.shift(1).fillna(0)); r.pop("account").to_frame("r").to_parquet(f"{R_}/acc_VO-EWMA.parquet"); O["account"] = r; sv("VO-EWMA", O)
def prem():
    """Is one-day and nine-day cover dear on the S&P 500 too? Index squared against squared moves that followed, close to close, no option costs."""
    s = mkt("^GSPC"); O = {}
    for nm, n, k in (("VIX9D", 9, 6), ("VIX1D", 1, 1), ("VIX", 30, 21)):
        i = (yj(f"/tmp/work/risk/y_%5E{nm}.json").c if nm != "VIX" else implied("SPY") * 100) / 100; r2 = s.r ** 2; f = r2.rolling(k).sum().shift(-k); q = pd.DataFrame(dict(i=i ** 2 * k / 252, f=f)).dropna(); e = mean_se((q.i - q.f) / q.i.mean(), max(20, 2 * k)); O[nm] = dict(days=len(q), first=str(q.index[0])[:10], premium_share_of_price=e["gain"], se=e["se"], p=e["p"], vol_points=100 * float(np.sqrt(q.i.mean() * 252 / k) - np.sqrt(q.f.mean() * 252 / k)), worst=float(((q.i - q.f) / q.i.mean()).min()))
    sv("prem", O)
if __name__ == "__main__":
    for a in sys.argv[1:]: globals()[a]()
