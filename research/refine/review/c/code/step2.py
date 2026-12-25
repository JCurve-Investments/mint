import sys; sys.path.insert(0, "/home/user/mint/research/refine/review/c/code")
from ledger import *
o = {}; M, m, R0 = go(.03); r0 = ret(R0); W = "2015-10-01"
fp = lambda k, v="spliced": [go(.03, v, hour=h, **k)[2][W:] for h in range(24)]
def cl(L): c = [int(x.closed.iloc[-1] - x.closed.iloc[0]) for x in L]; return dict(mean=float(np.mean(c)), most=max(c), hours_with=sum(z > 0 for z in c), lowest_cover_less_demand=min(float(x.cover.min()) for x in L))
# (a) terms
T = {"as specified 95/1": {}, "Binance-like 95/1, coins sold at once below -1 pt": dict(neglim=.01), "loss settled at once by selling coins, .2% fee": dict(neglim=0.), "same, 90/2, .5% fee": dict(neglim=0., hair=.9, mm=.02, negcost=.005), "90/2, debt at 18% a year": dict(hair=.9, mm=.02, bor=.14), "80/5": dict(hair=.8, mm=.05), "HARSHEST: 80/5, settled at once, .5% fee": dict(hair=.8, mm=.05, neglim=0., negcost=.005), "50/2": dict(hair=.5, mm=.02), "debt at 88% a year (.01% an hour)": dict(bor=.836)}
o["terms"] = {}
for n, k in T.items():
    for X in (.16, .1875, .24): L = fp(k | dict(X=X)); o["terms"][f"{n} | X {X}"] = cl(L) | dict(gain_vs_spec=float(np.mean([gain(ret(go(.03, hour=h, **(k | dict(X=X)))[2]), r0, "2020")[0] for h in (0, 8, 16)])), conv_a_year=float((L[0].conv.iloc[-1] - L[0].conv.iloc[0]) / 9.75))
# real history with late moves
o["late"] = {f"{d} h, {n}, X {X}": cl(fp(dict(delay=d, X=X, **k))) for d in (24, 72, 168) for n, k in (("95/1", {}), ("80/5", dict(hair=.8, mm=.05))) for X in (.16, .1875, .24)}
# (b) planted path from every past day (24 check hours), no money moved; corrections as in C1/C4 at 00:00 with what stands there
def block(mult, hrs, hair, mm, X=.16):
    n = z = nr = 0; bs = []; ex = []; act = []
    for h in range(0, 24, 3):
        x = go(.03, hour=h, X=X)[2][W:]; cx, D, ck, q, g, c = [(x[k] / x.E).values.copy() for k in ("cx", "D", "ck", "q", "g", "cash")]; al = np.zeros(len(cx), bool); net = cx + ck + q; e0 = (cx + np.maximum(D, 0)) / 2; mx = e0.copy(); bl = 0 * e0; sh = q < -.05; f = mult ** (1 / hrs) - 1
        for i in range(1, hrs + 1):
            D += q * f; cx *= 1 + f; ck *= 1 + f; q *= 1 + f; al |= (q < 0) & (hair * cx + D < mm * -q); E = cx + ck + D + g + c; mx = np.maximum(mx, (cx + np.maximum(D, 0)) / 2 / E)
            bl = np.maximum(bl, ((cx + np.maximum(D, 0)) / 2 + .125 * np.maximum(-q, 0)) / E)
            if i % 24 == 0: S = cx + ck; t = np.where(np.abs(S - .375 * E) > .0375 * E, .375 * E - S, 0.); t = np.maximum(t, -cx); t = np.where(t > 0, np.minimum(t, np.maximum(D + hair * cx - mm * abs(q), 0)), t); cx += t; D -= t * 1.0012 if False else t; q -= t
        n += len(cx); z += al.sum(); nr += sh.sum(); act.append((al & sh).sum()); ex.append(mx.max()); bs.append(bl.max())
    return dict(closed_share_all_days=float(z / n), closed_share_when_short=float(z / max(nr, 1)), one_exchange_holds_up_to=100 * float(max(ex)), loss_if_it_fails_then=100 * float(max(bs)))
o["blocked"] = {f"x{mu} in {hr} h, {n}, X {X}": block(mu, hr, a, b, X) for mu in (1.4, .5) for hr in (24, 72, 168) for n, a, b in (("95/1", .95, .01), ("80/5", .8, .05)) for X in (.16, .1875, .24)}
# rise that closes from rule-allowed worst state
def rise(cx, D, q, a, b): return (a * cx + D - b * q) / (q * (1 + b) - a * cx)
o["rise_that_closes"] = {n: [round(100 * rise(cx, D, .375, a, b), 1) for a, b in ((.95, .01), (.9, .02), (.8, .05))] for n, (cx, D) in dict(fresh=(.16, 0.), dollars_minus5=(.16, -.05), both_at_limit=(.112, -.05), fresh_19=(.1875, 0.), both_limit_19=(.13125, -.05), fresh_24=(.24, 0.), both_limit_24=(.168, -.05)).items()}
for h in (0,): x = go(.03, hour=h)[2]["2015-10-01":]; rr = pd.Series([rise(a, b, -c, .95, .01) if c < -.2 else np.nan for a, b, c in zip(x.cx / x.E, x.D / x.E, x.q / x.E)], x.index); o["rise_that_closes_past_states"] = dict(median=100 * rr.median(), worst=100 * rr.min(), p5=100 * rr.quantile(.05), when=str(rr.idxmin())[:10])
# (c) joint
x = R0[W:]; e = x.E; ex = (x.cx + x.D.clip(lower=0)) / e; sh = (-x.q).clip(lower=0) / e; k = x.ck / e; j = lambda s: dict(avg=100 * float(s.mean()), worst=100 * float(s.max()))
o["joint"] = dict(one_exchange=j(ex / 2 + .125 * sh), two_exchanges=j(ex + .25 * sh), one_keeper=j(k / 2), both_keepers_one_custodian=j(k), one_exchange_is_also_the_custodian_of_both=j(ex / 2 + .125 * sh + k), exchange_is_custodian_of_one=j(ex / 2 + .125 * sh + k / 2), all_coin_companies=j(ex + k + .25 * sh), record_one=j(.5 + .25 * sh), keepers_frozen_price_up_25_short_naked=j(k * 0 + .25 * sh))
# (d) funding
D_ = {}
for f in (.03, 0., -.05, -.12):
    a = go(.03, full=np.full(M.n, f))[2]; b = go(.03, full=np.full(M.n, f), S=.0001)[2]; ra, rb = ret(a), ret(b); D_[f] = {}
    for yr in (("2020-01-01", "2025-06-26"), ("2022-01-01", "2025-06-26")): D_[f][yr[0][:4]] = dict(vs_3pct=gain(ra, r0, *yr)[0], growth=dd.metrics(ra[yr[0]:yr[1]], dd.rf(M)[yr[0]:yr[1]])["cagr"])
    wbd = np.asarray(m["wb"])[::4]; sel = M.days >= "2022-01-01"; ir = M.ir[sel] * 365; X = .5 * wbd[sel]; D_[f]["pair_over_Tbills_all_375"] = 100 * float((.375 * (f - ir)).mean() - .0025 * .215); D_[f]["short_part_only_vs_coins_equal_trend"] = 100 * float(((.375 - np.minimum(X, .375)) * (f - ir)).mean()); D_[f]["at_todays_bill_4.1pct_short_part"] = 100 * float((.375 - np.minimum(X, .375)).mean() * (f - .0409))
    p = (ra - r0).values; D_[f]["loss_by_months"] = {mo: [round(100 * float(q), 2) for q in (lambda s: (s.mean(), s.min()))(np.convolve(p[M.days[:len(p)] >= "2020"], np.ones(mo * 30), "valid"))] for mo in (3, 6, 12)}
o["funding"] = {str(k): v for k, v in D_.items()}
o["funding_closings_-12pct"] = cl([go(.03, full=np.full(M.n, -.12), hour=h)[2][W:] for h in range(24)])
# (e) small
x = R0["2020":"2025-06-26"]; yrs = len(x) / 365; wb = np.asarray(m["wb"]); dw = np.abs(np.diff(wb))[4 * (M.days < "2020").sum():]; dw = dw[dw > 1e-9] * .25
o["small"] = dict(order_tickets_a_year=float((x.orders.iloc[-1] - x.orders.iloc[0]) / yrs), moves_a_year=float((x.moves.iloc[-1] - x.moves.iloc[0]) / yrs), days_with_orders=float((x.orders.diff() > 0).mean() * 365), trend_order_per_exchange_pct=[100 * float(np.quantile(dw, q)) for q in (0, .1, .5, .9)], size={A: dict(median_order=round(A * float(np.median(dw))), smallest=round(A * float(dw.min())), collateral_per_exchange=round(.08 * A), move_cost_pts={f"${c}": round(100 * c * (x.moves.iloc[-1] - x.moves.iloc[0]) / yrs / A, 2) for c in (2, 5, 15, 35)}, neg_limit_5000_in_points=round(500000 / A, 1)) for A in (10000, 25000, 50000, 100000)})
# (f) ten years
rng = np.random.default_rng(5); N = 400000; Ls = (ex / 2 + .125 * sh).values; Lr = (.5 + .25 * sh).values; Lk = (k / 2).values; F = {}
for p in (.005, .01, .03):
    for common in (0., .5):
        res = {}
        ind, com = p * (1 - common), p * common; a = np.ones(N); b = np.ones(N)
        for y in range(10):
            i = rng.integers(0, len(Ls), N); c = rng.random(N) < com; f1 = c | (rng.random(N) < ind); f2 = c | (rng.random(N) < ind); a *= 1 - Lr[i] * f1; b *= 1 - Ls[i] * f1 - Ls[i] * f2
            for _ in range(2): b *= 1 - Lk[i] * (rng.random(N) < .001)
        for n, q in (("recorded", a), ("safe", b)): L = 100 * (1 - q); res[n] = dict(expected=L.mean(), over10=100 * (L > 10).mean(), over20=100 * (L > 20).mean(), over40=100 * (L > 40).mean(), any=100 * (L > 0).mean())
        F[f"{100*p:g}% a year, {'half of failures shared' if common else 'independent'}"] = res
o["ten_years"] = F; save("step2", o)
