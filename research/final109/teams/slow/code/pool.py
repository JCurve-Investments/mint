"""Pooling of all evidence with the spread between markets measured from the markets, then status.py."""
from common import *
S0, V = 1.88, 14.
def pts(s, l, w=.2): return V * ((S0 + w * s) / np.sqrt(1 + w * w + 2 * w * l) - S0)
def best(s, l): return max(0., max(pts(s, l, w) for w in np.arange(0, 1.01, .01)))
def tau_of(d, y=None):
    """Spread of true rewards between the markets of one panel, beyond what their length explains (taking their common movement into account)."""
    x = np.array(list(d["by_market"].values()), float); T_ = (pd.Timestamp(d["last"]) - pd.Timestamp(d["first"])).days / 365.25; n = d.get("markets_a_day") or len(x); Y = max(T_ * n / len(x), 1.); se = d["single_gross"]["se"]; rho = float(np.clip((se * se * T_ - 1 / n) / (1 - 1 / max(n, 1.01)), 0, .9)); return float(np.sqrt(max(np.var(x, ddof=1) - (1 - rho) / Y, 0))), len(x), Y, rho
J = lambda p, c: json.load(open(f"/tmp/work/info/{p}/{c}.json")); E_ = lambda c: json.load(open(glob.glob(f"/home/user/mint/research/resolve153/teams/*/entries/{c}.json")[0])); g_ = lambda d: (d["sr"], d["se"])
G, Lq, S1, TC = (json.load(open(f"{O}/{n}.json")) for n in ("G", "L", "S", "TC")); R = {}
def fin(code, own, oth, cost, link, tau, years, note="", yo=10., basket=None):
    """own, oth: lists of (SR before costs, error); cost: SR lost to trading on MINT's asset; yo, years: years behind own and other evidence; basket: (net SR, error) of all other markets traded as one book."""
    o = {}; l0 = min(link, 0.)
    for nm, t in (("measured", max(tau, .05)), ("assumed", .15)):
        P5 = lambda k: S.pool([(a, q * (yo / (yo + k)) ** .5) for a, q in own] + [(a, float(np.hypot(q * (years / (years + k)) ** .5, t))) for a, q in oth]); s, e = P5(0); f = lambda k: s - k * cost
        o[nm] = dict(sr=f(1), se=e, sr_x2=f(2), hi=f(1) + 1.645 * e, chance=S.shrink(f(1), e, S.PRIOR_SR)[2], est=pts(f(1), link), se_pts=(pts(f(1) + e, link) - pts(f(1) - e, link)) / 2, x2=pts(f(2), link), upper20=pts(f(1) + 1.645 * e, link), upper95=best(f(1) + 1.645 * e, l0))
        if nm == "measured": eff = lambda k, e=e, P5=P5: (k, e, P5(k)[1])
    m = o["measured"]; bar = next(x for x in np.arange(-1, 1.5, .002) if best(x, l0) > .10)
    def st5(k): _, e, e2 = eff(k); return S.settle(m["sr"], m["se"], 1., max((e / e2) ** 2 - 1, 1e-6), prior=S.PRIOR_SR, tiny=float(bar))
    q = st5(5); ys = next((y for y in (1, 2, 3, 5, 7, 10, 15, 20, 30, 50, 75, 100, 150, 200) if st5(y)["settled"] >= .5), None); test = lambda k: k["chance"] <= .05 or k["upper95"] <= .10; bh = None if basket is None else best(basket[0] + 1.645 * basket[1], 0.); rj = test(m) and (bh is None or bh <= .10); ra = test(o["assumed"]) and (bh is None or bh <= .10)
    R[code] = dict(o, tau=tau, link=link, cost_sr=cost, years=years, settle5=q, years_to_settle=ys, rejected=rj, rejected_if_assumed=ra, own_market_rejected=test(m), basket=basket, basket_upper=bh, sr_bar=float(bar), parts=dict(own=own, other=oth), note=note)
    print(f"{code:17s} tau {tau:.2f} link {link:+.2f} SR {m['sr']:+.3f} ({m['se']:.3f}) hi {m['hi']:+.2f} est {m['est']:+.2f} ({m['se_pts']:.2f}) x2 {m['x2']:+.2f} upbest {m['upper95']:.2f} chance {m['chance']:.3f} | assumed: up {o['assumed']['upper95']:.2f} ch {o['assumed']['chance']:.2f} | basket up {bh if bh is None else round(bh, 2)} | {'REJECT' if rj else 'open'}{'' if rj == ra else ' (assumed differs)'} settle5 {q['settled']:.2f} (yes {q['supported']:.2f}) years {ys} {note}")
def std_(code, src="out", extra_own=(), extra_oth=(), drop_own=False, yo=None):
    d = J(src, code); r = d["own"]["real"]; ns = {k: v for k, v in d["new"].items() if "all other" not in k and "of these" not in k and "(used)" not in k and "India" not in k and " only" not in k and "minus" not in k}
    if code == "GBTC-MOOD": ns = {k: v for k, v in ns.items() if "3 groups" in k}
    ts = [tau_of(v) for v in ns.values()]; k = sum(t[1] for t in ts); tau = float(np.sqrt(sum(t[0] ** 2 * t[1] for t in ts) / k)); yrs = max((pd.Timestamp(v["last"]) - pd.Timestamp(v["first"])).days / 365.25 for v in ns.values())
    fin(code, ([] if drop_own else [g_(r["own_gross"])]) + list(extra_own), [g_(v["single_gross"]) for v in ns.values()] + list(extra_oth), r["cost_in_sr"], r["link_with_mint"], tau, yrs, f"other markets {k}", yo=yo or r["own_gross"]["years"], basket=g_(d["new"][d["first"]]["basket_net"]))
for c in "HASH ADDRESSES GBTC-MOOD BRK2-STABLE FG-GOLDPREM MARKETS1-COMPANY REV2-FEAT".split(): std_(c)
for c in "FG-DISP SHARES-BTC".split(): std_(c, "hold")
std_("GOLD-COT", extra_own=[g_(TC["C gold monthly"])], extra_oth=[g_(TC["C ten markets"]["single_gross"])])
for c in ("GOLD-MACRO", "TM-GOLDFAC", "GOLD-G7"): u = J("out", c)["new"]["gold future, all years (used)"]["single_gross"]; std_(c, extra_own=[g_(u), g_(G[c]["gross"])], drop_own=True, yo=25.)       # the gold future from 2000 contains MINT's years
a = S1["all"]; d = J("hold", "BTC-STOCKS"); n = d["new"]["producers of 5 materials"]; t = tau_of(n); fin("BTC-STOCKS", [g_(a["gross"])], [g_(n["single_gross"])], a["gross"]["sr"] - a["net"]["sr"], a["money"]["link_with_mint"], t[0], 26., "clock repaired, all shares")
a = S1["all, only beyond 1"]; fin("BTC-STOCKS beyond1", [g_(a["gross"])], [], a["gross"]["sr"] - a["net"]["sr"], a["money"]["link_with_mint"], .05, 6.6, "secondary")
d = J("hold", "TRENDFUND-GOLD"); n = next(iter(d["new"].values())); t = tau_of(n); g1 = TC["T2 gold alone"]; fin("TRENDFUND gold", [g_(g1["gross"])], [g_(n["single_gross"]), g_(TC["T"]["single_gross"])], g1["gross"]["sr"] - g1["net"]["sr"], TC["money"]["link_with_mint"], t[0], 45., "one market")
a, q = TC["T2 12 futures, measured cost 1999-2025"], TC["T"]; fin("TRENDFUND basket", [g_(a["gross"])], [g_(q["gross"])], a["gross"]["sr"] - a["net"]["sr"], TC["money"]["link_with_mint"], .15, 43., "12 futures and 13 older markets, whole baskets")
fin("TRENDFUND 1999+", [g_(a["gross"])], [], a["gross"]["sr"] - a["net"]["sr"], TC["money"]["link_with_mint"], .05, 23.5, "seen years only, picked list")
usb = S.pool([g_(Lq["US clue, Bitcoin 2011-2014"]["net"]), g_(Lq["US clue, Bitcoin 2015-2025 (seen)"])]); fb = ((Lq["foreign clue, Bitcoin 2011-2025"]["net"]["sr"] + Lq["foreign clue, Ether 2016-2025"]["net"]["sr"]) / 2, .5 * np.sqrt(.383 ** 2 + .467 ** 2 + 2 * .73 * .383 * .467)); sh = g_(J("out", "LIQUIDITY-BTC")["new"]["three central banks, own share market"]["single_net"]); m1 = g_(Lq["M1"]["single_net"]); print("LIQ parts", usb, fb, sh, m1)
v = np.array([usb, fb, sh]); w = 1 / v[:, 1] ** 2; mu = (w * v[:, 0]).sum() / w.sum(); q = (w * (v[:, 0] - mu) ** 2).sum(); tl = float(np.sqrt(max(0, (q - 2) / (w.sum() - (w ** 2).sum() / w.sum())))); print("tau between liquidity sources", tl)
fin("LIQUIDITY-BTC", [usb], [fb, sh], .01, .04, tl, 14.5, "planned pool without M1"); fin("LIQUIDITY + M1", [usb], [fb, sh, m1], .01, .04, tl, 14.5, "with M1 stand-in, as planned")
# baskets of the quant team: share of cost taken from its own numbers
f = lambda c: (E_(c)["new_evidence"][2]["sr"], E_(c)["new_evidence"][2]["se"]); fin("GOLD-REV", [(-.184 + .05, .216)], [f("GOLD-REV")], .05, .01, .05, 41., "P226 part before costs is estimated"); fin("GOLD-DIPS", [(.168 + .04, .189)], [f("GOLD-DIPS")], .04, .03, .05, 50.); fin("MONTH-TURN all years", [(.22 + .1, .2)], [f("MONTH-TURN")], .1, .06, .05, 35.); r = E_("MONTH-TURN")["periods"]["from_2015"]; fin("MONTH-TURN", [(.22 + .1, .2)], [(r["sr"] + .1, r["se"])], .1, .06, .05, 10.5, "recent years only")
e = E_("VIEWS-BTC"); d = J("hold", "VIEWS-BTC"); n = next(iter(d["new"].values())); print("VIEWS parts", e["pooled"]["parts"], n["single_gross"]); pp = [x for x in e["pooled"]["parts"] if x.get("own")]; t = tau_of(n); fin("VIEWS-BTC", [g_(x) for x in e["pooled"]["parts"] if x is not e["pooled"]["parts"][-1]], [g_(n["single_gross"])], .05, 0., t[0], 9., "coin part after costs")
# replacements of MINT's own gold rule, in points
def rep(code, own, cls, extra, years):
    v = np.array([x[:2] for x in cls], float); w = 1 / v[:, 1] ** 2; mu = (w * v[:, 0]).sum() / w.sum(); q = (w * (v[:, 0] - mu) ** 2).sum(); tau = float(np.sqrt(max(0, (q - len(v) + 1) / (w.sum() - (w ** 2).sum() / w.sum())))); k = 4.65; o = {}
    for nm, t in (("measured", max(tau, .05)), ("assumed", .15)):
        m = (mu, np.hypot(w.sum() ** -.5, t)); s, e = S.pool([own, (m[0] * k, m[1] * k)] + [(a * k, c * k) for a, c in extra]); o[nm] = dict(est=s, se=e, upper95=s + 1.645 * e, chance=S.shrink(s, e)[2])
    m = o["measured"]; q = S.settle(m["est"], m["se"], years, 5); R[code] = dict(o, tau=tau, settle5=q, years=years, years_to_settle=S.years_to_settle(m["est"], m["se"], years), rejected=m["chance"] <= .05 or m["upper95"] <= .1); print(code, "tau", round(tau, 3), {a: {i: round(j, 3) for i, j in b_.items()} for a, b_ in o.items()}, q, R[code]["years_to_settle"])
cl = lambda c: [x for x in E_(c)["secondary"][0]["value"].values()]; mm = G["GOLD-MOM12"]["net"]
L_ = [(-.25, .37), (.37, .36), (.46, .37)]; mi, al = L_[0], ((.37 + .46) / 2, .34); s_, e_ = S.pool([mi, al]); print("LEARN pooled", s_, e_, S.shrink(s_, e_), S.settle(s_, e_, 20, 5), S.years_to_settle(s_, e_, 20)); R["GOLD-LEARN"] = dict(measured=dict(est=s_, se=e_, upper95=s_ + 1.645 * e_, chance=S.shrink(s_, e_)[2]), settle5=S.settle(s_, e_, 20, 5), years_to_settle=S.years_to_settle(s_, e_, 20), rejected=False)
rep("GOLD-CALM", (-.15935, .62009), cl("GOLD-CALM"), [], 50.); rep("GOLD-MOM12", (-2.08447, .85924), cl("GOLD-MOM12"), [(mm["sr"], mm["se"])], 50.)
dump("pool", R)
