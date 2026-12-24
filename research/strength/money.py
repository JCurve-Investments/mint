"""Beside MINT: robustness of the money result, the version without single-share shorts, funds, short bans, account size. Everything here except the first line is secondary or after looking."""
from core import *
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()): import main as M_
res, T, dbook, cal, D = M_.res, M_.T, M_.dbook, M_.cal, M_.D; O = {}
def dl(c): x = pd.read_csv(f"{JKP}/pfd/{c}.zip", parse_dates=["date"]); x = x[x.date < END]; R = x.pivot(index="date", columns="pf", values="ret"); N = x.pivot(index="date", columns="pf", values="n"); return R[N.min(axis=1) >= 20]["2010":]
def mk(f): x = pd.read_csv(f"{JKP}/{f}.zip", parse_dates=["date"]); x = x[(x.date < END) & (x.date >= "2010")]; return x.pivot(index="date", columns="location", values="ret").reindex(columns=SHORTABLE)
L = {c: dl(c) for c in SHORTABLE}; idx = mk("mktdvw"); eqm = mk("mktd")
comb = daily_book
def hedged(level, m): 
    k = COSTS[level]; c = {q: (T / 2 * (k["tr"][0] + k["tax"] * TAX.get(q, 0)) + k["wh"] * .025 + (0 if level == "none" else .001)) / 252 for q in SHORTABLE}; X = pd.DataFrame({q: L[q][3.0] - m[q].reindex(L[q].index) - c[q] for q in SHORTABLE}); return cal(comb(X)[0])
def report(nm, f, **kw):
    n = f("base"); j = res.judge(f("none"), n, f("heavy"), late=n.shift(1).fillna(0), **kw); a = j.pop("account"); m = res.b.mint()["best"][a.index]; s = res.b.gain(m["2020-07":], a["2020-07":]); O[nm] = dict({k: j[k] for k in ("eq_pp", "se", "lo", "hi", "p", "x2cost_pp", "late_pp", "gross_pp", "capital_share", "sharpe_mint", "sharpe_new", "worst_fall_new", "link_with_mint", "by_year", "window")}, own=j["own"], since_jul_2020=s); q = O[nm]; print(f"{nm:62s} {q['eq_pp']:+.2f} ({q['se']:.2f}) p {q['p']:.3f} heavy {q['x2cost_pp']:+.2f} gross {q['gross_pp']:+.2f} late {q['late_pp']:+.2f} Jul20+ {s['gain']:+.2f} ({s['se']:.2f}) money {q['capital_share']:.2f} own {q['own']['sr']:.2f} link {q['link_with_mint']:.2f}"); return a
B = {l: cal(dbook(l)) for l in COSTS}; a = report("plain rule (registered)", lambda l: B[l])
for sh in (.1, .3): report(f"plain rule, {sh:.0%} of MINT's risk", lambda l: B[l], share=sh)
report("bought side, hedged with a real index (big companies count most)", lambda l: hedged(l, idx)); report("bought side, hedged with the capped market", lambda l: hedged(l, eqm))
# short bans: positions closed in the banned countries
def banned(l):
    X = D.copy() - pd.Series({c: yearly_cost(c, l, T) / 252 for c in D}); 
    for c in ("fra", "esp", "ita", "bel"): X.loc["2011-08-12":"2012-02-29", c] = np.nan; X.loc["2020-03-17":"2020-05-18", c] = np.nan
    return cal(comb(X, D)[0])
report("closed where short selling was banned", banned)
for nm, S in (("without the US", [c for c in SHORTABLE if c != "usa"]), ("big five only: us jp gb fr de", ["usa", "jpn", "gbr", "fra", "deu"]), ("US only", ["usa"])): report(nm, lambda l, S=S: cal(comb(D[S] - pd.Series({c: yearly_cost(c, l, T) / 252 for c in S}))[0]))
def no_nov(l): x = B[l].copy(); x["2020-11-01":"2020-11-30"] = 0; return x
report("November 2020 left out (hindsight, diagnosis only)", no_nov)
# funds: five fund pairs, daily, both legs filled at the close; lending .5%, spread .05% a side, trades twice a year plus resizing
E = "/home/user/raw/etf"
def px(m): j = json.load(open(f"{E}/{m}.json"))["chart"]["result"][0]; t = pd.to_datetime(j["timestamp"], unit="s").normalize(); s = pd.Series(np.array(j["indicators"]["adjclose"][0]["adjclose"], float), t).dropna(); return s[(s > 0) & (s.index < END)].loc[lambda z: ~z.index.duplicated()]
Q = {}
for x, y in (("MTUM", "SPY"), ("IMTM", "EFA"), ("EEMO", "EEM"), ("XMMO", "MDY"), ("IEFM.L", "IMEU.L")): p = pd.concat([px(x), px(y)], axis=1).dropna(); med = p.rolling(5, center=True, min_periods=3).median(); p = p.where((p / med - 1).abs() < .12).ffill(); r = p.pct_change(); Q[x] = r.iloc[:, 0] - r.iloc[:, 1]
Q = pd.DataFrame(Q)["2013-05":]
for nm, S in (("five real fund pairs", list(Q)), ("two world funds only: MTUM-SPY and IMTM-EFA", ["MTUM", "IMTM"])): report(nm, lambda l, S=S: cal(comb(Q[S] - {"none": 0, "light": .005, "base": .008, "heavy": .016}[l] / 252)[0]))
# trading caused by changing country sizes
W = comb(D)[1].fillna(0)["2012":]; O["country_resizing_trades_a_year"] = float(W.diff().abs().sum(axis=1).mean() * 252 * 2); q = (B["base"].reindex(a.index)); w = ((a - res.b.mint()["best"][a.index]) / q.where(q.abs() > 1e-9)).ffill(); O["book_resizing_trades_a_year_share_of_book"] = float(w.diff().abs().mean() * 365 * 2 / w.mean()); print("country resizing, units a year", O["country_resizing_trades_a_year"], "book resizing", O["book_resizing_trades_a_year_share_of_book"])
# in MINT's bad times, and money
m = res.b.mint(); z = B["base"].reindex(m.index).fillna(0); mb = m.best.resample("ME").sum(); zb = z.resample("ME").sum(); k = mb <= mb.quantile(.1); O["book_in_mints_worst_tenth_of_months_pct"] = float(zb[k].mean() * 100); O["book_all_months_pct"] = float(zb.mean() * 100); u = .5 * m.h_btc + .5 * m.h_gold + .5625; g = O["plain rule (registered)"]["capital_share"]; O["days_mint_uses_over_100pct"] = float((u > 1).mean()); O["days_over_100pct_with_book_margin_half_of_each_side"] = float((u + g > 1).mean()); O["same_margin_15pct_each_side"] = float((u + .3 * g > 1).mean())
for nm, names, fee in (("about 100 shares a side (old list)", 97, 1.5), ("20 shares a side", 20, 1.5)): orders = T * names; O[f"orders: {nm}"] = dict(orders_a_year=float(orders), minimum_fees_a_year=float(orders * fee), account_where_fees_cost_a_quarter_point=float(orders * fee / .0025), on_10000_pct=float(orders * fee / 100))
s = O["plain rule (registered)"]["own"]["sr"]; O["years_of_forward_profit_needed_80pct"] = float((2.486 / s) ** 2); print({k: v for k, v in O.items() if not isinstance(v, dict) or k.startswith("orders")}); save("money", O)
lv = lambda t, b_: {c: T * (t + TAX.get(c, 0)) + b_ + .15 * .025 for c in SHORTABLE}
print("break-even grid (points a year beside MINT): rows trading cost a side, columns lending fee"); G = {}
for t in (.0005, .001, .002, .003): 
    G[t] = {}
    for f in (.005, .01, .02, .04): x = cal(comb(D - pd.Series(lv(t, f)) / 252, D)[0]); n, _, _ = res.stream(x); G[t][f] = res.b.gain(res.b.mint()["best"][n.index], n)["gain"]
    print(t, {k: round(v, 2) for k, v in G[t].items()})
O["grid"] = G; save("money", O)
