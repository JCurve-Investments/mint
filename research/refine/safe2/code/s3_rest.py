"""Mark 8 (second opinion), the low funding option, small accounts."""
from ledger2 import *
sys.path[:0] = [R0 + "safe/code", R0 + "final/code"]
o = {}; HR = range(24); M, m, vb, _ = J.world(.03); b = dd.account(M, m)
# ---- low funding, final's rule rebuilt by calling its own functions
import fund as FD
f, T = FD.panel(btc=True)["BTCUSDT"], FD.bill(); sw = pd.read_csv(R0 + "final/out/fund_switch_daily.csv", index_col=0, parse_dates=True).pair_on; on0 = FD.rule2(f, T, .5); o["switch days unlike final's file"] = int((on0.reindex(sw.index) != sw).sum())
MA, mA, _, _ = J.world("actual"); day = lambda s: s.reindex(MA.days).fillna(1.).values
A = ret(go2("actual", **V2)[2]); Rn = go2("actual", on=day(on0), **V2)[2]; B = ret(Rn); d = (B - A)["2020":E1]; c = dd.rf(MA)["2020":E1]
o["option on real funding"] = dict(minus_always_on=gain(B, A, "2020"), by_year={int(y): 100 * float(q.sum()) for y, q in d.groupby(d.index.year)}, days_off=float(100 * (1 - on0.mean())), switches=int(on0.diff().abs().sum()), growth=[dd.metrics(A["2020":E1], c)["cagr"], dd.metrics(B["2020":E1], c)["cagr"]], fall=[dd.metrics(A["2020":E1], c)["maxdd"], dd.metrics(B["2020":E1], c)["maxdd"]], first_failed_form_closings=closings([go2("actual", on=day(on0), hour=h, mu=.5, **V2)[2] for h in HR])["total"], closings=closings([go2("actual", on=day(on0), hour=h, **V2)[2] for h in HR]), one_exchange_worst=float(exch_loss(Rn).max()))
o["planted spells of 12 months"] = {}
for F_ in (0., -5., -12.):
    keep, lose, cl = [], [], 0
    for s in pd.date_range("2020-01-01", "2024-04-01", freq="QS"):
        g = f.copy(); e = s + pd.Timedelta(days=364); g[s:e] = F_; on = FD.rule2(g, T, .5); full = MA.fund.copy(); k = MA.days.get_indexer(g.index); full[k] = g.values / 100
        x = ret(go2("actual", full=full, **V2)[2]); R = go2("actual", full=full, on=day(on), **V2)[2]; y = ret(R); z = slice(s, e + pd.Timedelta(days=90)); keep.append(100 * float((y - x)[z].sum())); lose.append(100 * float((x - A)[z].sum())); cl += closings([R])["total"]
    o["planted spells of 12 months"][f"{F_:g}%"] = dict(always_on_loses_against_history=float(np.mean(lose)), rule_saves=float(np.mean(keep)), rule_saves_range=[min(keep), max(keep)], starts=len(keep), closings_at_one_hour=cl)
# ---- second opinion
import safelib as SL
Q = dict(kap=.24, trig=.05, settle=1, fs=.0005, cfee=.0025, coll=2, every=24); MS = SL.real(.03); mS = SL.mint(MS); bS = SL.account(MS, mS)
def two(**k): L = [SL.run(MS, mS["wb"], mS["wg"], off=h, **(Q | k)) for h in HR]; return dict(closings=int(sum(a["2015-07-26":].forced.sum() for a, _ in L)), gain_2020=gain(L[0][1], bS, "2020"), worst_exchange=max(float((50 * (a.coins_ex + a.cash_ex.clip(lower=0)) + 12.5 * (-a.perp).clip(lower=0))["2015-07-26":].max()) for a, _ in L))
o["second opinion"] = {"95/1": two(), "80/5": two(hair=.8, mm=.05), "50/2": two(hair=.5, mm=.02)}; o["judge on the same"] = gain(ret(J.go(.03, **V2)[2]), b, "2020")
# ---- small accounts
R = J.go(.03, **V2)[2]; x = R["2020":E1]; yr = len(x) / 365; wb = np.asarray(m["wb"]); k0 = 4 * int((M.days < "2020").sum()); dw = np.abs(np.diff(wb))[k0:]; dw = dw[dw > 1e-9] * .25; mv = float((x.moves.iloc[-1] - x.moves.iloc[0]) / yr); od = float((x.orders.diff() > 0).mean() * 365); tk = float((x.orders.iloc[-1] - x.orders.iloc[0]) / yr)
s = dict(moves_a_year=mv, order_days_a_year=od, order_tickets_a_year=tk, median_order_per_exchange_pct=100 * float(np.median(dw)), smallest_order_pct=100 * float(dw.min()))
s["points a year"] = {A_: dict(program=round(100 * (5 * mv + 240) / A_, 2), hand=round(100 * 15 * mv / A_, 2), median_order=round(A_ * float(np.median(dw)))) for A_ in (10000, 25000, 50000, 75000, 100000, 250000)}; s["smallest at .5 a year"] = dict(program=(5 * mv + 240) / .005, hand=15 * mv / .005)
hand = {}; r2 = ret(R)
for h in range(4): w = pd.Series(np.where(np.arange(len(wb)) % 4 == h, wb, np.nan)).ffill().fillna(0.).values; Rh = go2(.03, wb=w, **V2)[2]; q = ret(Rh)["2020":E1]; hand[f"{6*h:02d} UTC"] = dict(minus_v2=gain(ret(Rh), r2, "2020"), since_2015=gain(ret(Rh), r2, "2015-10"), fall=dd.metrics(q, dd.rf(M)["2020":E1])["maxdd"], order_days=float((Rh["2020":E1].orders.diff() > 0).mean() * 365))
s["one execution a day"] = hand; o["small"] = s; save("rest", o)
for k, v in o.items(): print(k, dd.clean(v))
