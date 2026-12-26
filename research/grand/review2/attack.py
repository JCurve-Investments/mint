"""Third step: corrections and attacks."""
import sys, json; sys.path.insert(0, "/home/user/w/r/research/grand/review2"); import engine as E; from engine import *
O = {}; tb = tbill(); q = lambda s: s["2020":]
def say(n, r, base=None):
    r = q(r); l = line(r); O[n] = l
    if base is not None: l["gain"] = gain(r, q(base), tb, "2020"); l["gain22"] = gain(r, q(base), tb, "2022")
    print(f"{n:44s} {l['ret']:6.2f} {l['fall']:5.2f} | {l['ret22']:6.2f} {l['fall22']:5.2f} | " + " ".join(f"{v:.1f}" for v in l["years"].values()) + (f" | gain {l['gain']['gain']:.2f} ({l['gain']['se']:.2f}) {l['gain22']['gain']:.2f} ({l['gain22']['se']:.2f})" if base is not None else ""))
W0, W2, g = btc_hold(), btc_hold(ma=200), gold_hold(); A, B = mint(W0, g), mint(W2, g); X = income_data(); fil = lambda r: r.reindex(DAYS).fillna(tb)
Iv = {}
for n, k in dict(first={}, no_borrow=dict(norm=True), late_day=dict(norm=True, late=1), midnight=dict(norm=True, midnight=True), both_timing=dict(norm=True, midnight=True, late=1), cost2=dict(norm=True, cost=.003), daily_reset=dict(norm=True, drift=0.), cap075=dict(norm=True, cap=.075), margin_alone=dict(norm=True, margin=True), half_funding=dict(norm=True, fund=.5)).items():
    r, D = income(X, detail=True, **k); Iv[n] = fil(r); say("income " + n, Iv[n]); O["income " + n]["max_used"] = float(D["2020":].gross.max()); O["income " + n]["days_over_100"] = float((D["2020":].gross > 1.0001).mean())
print("first: most used, share of days above 100%", O["income first"]["max_used"], O["income first"]["days_over_100"]); I = Iv["no_borrow"]
base = mix(A, tb); C = mix(B, I); S = dict(MINT=A, MINT200=B, base=base, cand=C)
print("--- final"); say("MINT", A); say("MINT200", B); say("60 MINT + bills", base); say("candidate", C, base); say("60 MINT200 + bills", mix(B, tb), base); say("60 MINT + income", mix(A, I), base)
G = mint(btc_hold(), gold_hold(gross=True)); say("MINT gold signal on fee-free gold", G); say("MINT200 gold signal on fee-free gold", mint(W2, gold_hold(gross=True)))
print("--- mixes"); fee = .001
say("base daily, fee", mix(A, tb, fee=fee)); say("cand daily, fee", mix(B, I, fee=fee), mix(A, tb, fee=fee)); mb = mix(q(A), q(tb), monthly=True, fee=fee); say("base monthly, fee", mb); say("cand monthly, fee", mix(q(B), q(I), monthly=True, fee=fee), mb)
print("--- income variants inside candidate")
for n in ("late_day", "midnight", "both_timing", "cost2", "daily_reset", "margin_alone", "half_funding"): say("cand income " + n, mix(B, Iv[n]), base)
print("--- MINT variants"); lag = np.c_[np.zeros(4), W2[:, :-1]]; lag0 = np.c_[np.zeros(4), W0[:, :-1]]
say("cand 6h late", mix(mint(lag, g), I), mix(mint(lag0, g), tb)); say("cand 2x trade costs", mix(mint(W2, g, mult=2.), I), mix(mint(W0, g, mult=2.), tb))
fd = (X["F"]["BTCUSDT"] * 365).reindex(DAYS).fillna(.03).values; f4 = np.repeat(fd, 4); say("MINT actual funding", mint(W0, g, fund=f4)); say("cand actual funding", mix(mint(W2, g, fund=f4), I), mix(mint(W0, g, fund=f4), tb)); say("cand no funding pair in MINT", mix(mint(W2, g, fund=0., upkeep=0.), I), mix(mint(W0, g, fund=0., upkeep=0.), tb))
say("MINT net pair, actual funding", mint(W0, g, pair="net", fund=f4)); say("MINT200 net pair, actual funding", mint(W2, g, pair="net", fund=f4)); say("MINT simple 20-day vol", mint(btc_hold(roll=True), g)); k0 = int((pd.Timestamp("2020-01-01") - D0).days); say("MINT brake index restarted 2020", mint(btc_hold(brake_from=k0), g))
print("--- theirs, gain measured above bills"); T = pd.read_csv("/home/user/w/run/front/candidate_daily.csv", index_col=0, parse_dates=True); a, b, t = T["60% MINT + T-bills"], T["candidate"], T["T-bills"]
full = .6 * T["MINT"] + .4 * tb[T.index]
for n, (x, y, z) in dict(their_bills=(b, a, t), full_bills=(b, full, tb)).items(): O["theirs gain " + n] = dict(g20=gain(x, y, z, "2020"), g22=gain(x, y, z, "2022")); print(n, O["theirs gain " + n])
raw = lambda x, y: float((x.mean() * y.std() / x.std() - y.mean()) * 36500); O["theirs raw formula"] = [raw(b, a), raw(b["2022":], a["2022":])]; print(O["theirs raw formula"]); say("their 60/40 with full bills", full)
print("--- years left out")
for y in ([2020], [2021], [2022], [2023], [2024], [2025], [2020, 2021]):
    m = ~q(C).index.year.isin(y); c_, b_, t_ = q(C)[m], q(base)[m], q(tb)[m]; ec, eb = c_ - t_, b_ - t_; O[f"without {y}"] = dict(cand=cagr(c_), base=cagr(b_), fall=fall(c_), gain=float((ec.mean() * eb.std() / ec.std() - eb.mean()) * 36500)); print(y, {k: round(float(v), 2) for k, v in O[f"without {y}"].items()})
print("--- best five trades"); px = btc().values; r6 = np.r_[px[1:] / px[:-1] - 1, 0.]; s20 = btc().index.searchsorted(pd.Timestamp("2020-01-01"))
def spells(h, lo=s20):
    on = h > 0; e = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0])); z = [(max(x, lo), y) for x, y in zip(e[::2], e[1::2]) if y > lo]; return sorted(z, key=lambda ab: -np.sum(h[ab[0]:ab[1]] * r6[ab[0]:ab[1]]))
def drop(W, per_book):
    V = W.copy()
    if per_book:
        for h in range(4):
            for x, y in spells(W[h])[:5]: V[h, x:y] = 0
    else:
        z = spells(W.mean(0)); O["best5 dates"] = [[str(btc().index[x])[:10], str(btc().index[min(y, len(px) - 1)])[:10], float(50 * np.sum(W.mean(0)[x:y] * r6[x:y]))] for x, y in z[:5]]; O["n_trades"] = len(z)
        for x, y in z[:5]: V[:, x:y] = 0
    return V
for pb in (False, True):
    n = "five per book" if pb else "five joint"; a5, b5 = mint(drop(W0, pb), g), mint(drop(W2, pb), g); say("MINT without best " + n, a5); say("base without best " + n, mix(a5, tb)); say("cand without best " + n, mix(b5, I), mix(a5, tb))
print(O["n_trades"], O["best5 dates"])
print("--- months"); bm = btc(); bm = bm.groupby(bm.index.to_period("M")).last(); bm = (bm / bm.shift() - 1)["2020":]; grp = pd.cut(bm, [-9, -.05, .05, 9], labels=["fell", "between", "rose"]); mm = pd.DataFrame({k: ((1 + q(v)).groupby(q(v).index.to_period("M")).prod() - 1) * 100 for k, v in S.items()} | dict(income=((1 + q(I)).groupby(q(I).index.to_period("M")).prod() - 1) * 100)); z = mm.groupby(grp, observed=True).agg(["mean", "sum"]); z["n"] = grp.value_counts(); print(z.round(2).to_string()); O["months"] = {str(k): dict(n=int((grp == k).sum()), mean={c: float(v) for c, v in mm[grp == k].mean().items()}, total={c: float(v) for c, v in mm[grp == k].sum().items()}, won={c: float(v) for c, v in (mm[grp == k] > 0).mean().items()}) for k in ("rose", "fell", "between")}
print("--- lookahead: rebuild with data ending 2023-06-30"); h0 = (W0.copy(), W2.copy(), g.copy(), I.copy()); E.END = pd.Timestamp("2023-07-01"); E.DAYS = pd.date_range(D0, "2023-06-30"); w0, w2, gg = E.btc_hold(), E.btc_hold(ma=200), E.gold_hold(); i2 = E.income(E.income_data(), norm=True); n = w0.shape[1]
O["truncation"] = dict(btc=float(np.abs(w0 - h0[0][:, :n]).max()), btc200=float(np.abs(w2 - h0[1][:, :n]).max()), gold=float((gg - h0[2].reindex(gg.index)).abs().max()), income=float((i2 - h0[3].reindex(i2.index))["2020":].abs().max())); print(O["truncation"])
O["shift of holdings"] = dict(avg_btc=float(W0[:, s20:].mean()), avg_btc200=float(W2[:, s20:].mean()), max_btc=float(W0.max()), max_gold=float(g.max()))
O["trend_turnover_pair_cost"] = float(.5 * .75 * np.abs(np.diff(W0.mean(0)))[s20:].sum() * .0015 / 5.5 * 100); print(O["shift of holdings"], "pair resizing cost not charged, points a year", O["trend_turnover_pair_cost"])
O["corr_income_pair"] = float(q(I).corr(q(A))); r3 = dict(first=json.load(open("/home/user/w/run/review2/first.json")), compare=json.load(open("/home/user/w/run/review2/compare.json")), attack=O); json.dump(r3, open("/home/user/w/r/research/grand/review2/results.json", "w"), indent=1, default=float)
