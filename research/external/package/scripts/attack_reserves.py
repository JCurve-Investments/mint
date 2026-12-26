"""Attacks on the two reserves with the rebuild's own engine. Use: python3 attack.py CACHE OUT.json"""
import sys, json; sys.dont_write_bytecode = True
from reserves import *
cache, out = sys.argv[1:3]; D = load(cache); A = {}; rng = np.random.default_rng(7)
C, P = crypto(D); G, GF = regulated(D); D["fut"] = futures_frame(D["btcf"], D["cb"]); r3 = lambda x: round(float(x), 3)
short = lambda s: {k: s[k] for k in ("extra", "worst_fall", "time_in_trade")}

# (a) no look-ahead, planted cases
bad = 0
for t in rng.choice(np.arange(60, 1950), 12, replace=False):
    c = C.index[t]; X = {}
    for k, v in D.items():
        if k == "fut": continue
        v = v.astype(float); m = np.asarray((v.index if v.index.tz is not None else v.index.tz_localize("America/New_York") + pd.Timedelta("16h")) >= c)
        X[k] = v
        if v.ndim == 1: v[m] = v[m].values * rng.uniform(-3, 5, m.sum())
        else: v.loc[m] = v.loc[m].values * rng.uniform(.5, 2, (m.sum(), 1))
    a, _ = crypto(X); b, _ = regulated(X); cut = c.tz_localize(None)
    bad += int(abs(a.ret[:t] - C.ret[:t]).max() > 1e-12) + int(abs(b.ret[b.index < cut - pd.Timedelta(days=1)] - G.ret[G.index < cut - pd.Timedelta(days=1)]).max() > 1e-12)
A["a_lookahead_failures_of_24"] = bad
S = dict(D); S.pop("fut"); n = len(C.index); path = 100 * np.exp(np.cumsum(rng.normal(0, .01, n)))
for flat in (True, False):
    z = dict(S); p = np.full(n, 100.) if flat else path
    for s in ("BTCUSDT", "ETHUSDT"):
        k = pd.DataFrame({c: p for c in ("open", "high", "low", "close")}, index=C.index); z[s, "spot"] = k; z[s, "perp"] = k; z[s, "fund"] = D[s, "fund"] * 0 + .0002
    z["bill"] = D["bill"] * 0 + .03; R, _ = crypto(z); A["a_planted_funding_21.9pct_" + ("flat" if flat else "random")] = dict(mean_reserve_yearly=r3(R.ret[30:].mean() * 36500), first_60_days=r3(R.ret[8:68].mean() * 36500), hand_flat=r3(.75 * 21.9))
    z = dict(S); u = D["cb"].copy(); u["close"] = 100. if flat else 100 * np.exp(np.cumsum(rng.normal(0, .003, len(u)))); z["cb"] = u
    f = futures_frame(D["btcf"], u); y = D["btcf"].copy(); 
    for c in ("open", "high", "low", "close"): y[c] = f.s * (1 + .20 * f.dte / 365)
    z["btcf"] = y; z["bill"] = D["bill"] * 0 + .03; R, _ = regulated(z)
    A["a_planted_gap_weekend_carry_" + ("flat" if flat else "random")] = r3((lambda Q: Q.ret[30:].sum() / Q.days[30:].sum() * 36500)(regulated(z, weekend_carry=True)[0]))
    A["a_planted_gap_20pct_" + ("flat" if flat else "random")] = dict(mean_reserve_yearly=r3(R.ret[30:].sum() / R.days[30:].sum() * 36500), hand_flat=r3(.5 * 20 + 1.5 - .125 - .5 * .05 * 12))
    y = y.copy(); y["close"] = f.s; z["btcf"] = y; R, _ = regulated(z); A["a_planted_zero_gap_extra_" + ("flat" if flat else "random")] = stats(R)["extra"]

# (b) margin path
b = {}
MK = {}
for s in P:
    try: k = binance(cache, "mark", s).high.reindex(C.index)
    except SystemExit: k = pd.Series(np.nan, C.index)
    MK[s] = k.fillna(np.minimum(D[s, "perp"].high, D[s, "spot"].high.reindex(C.index) * 1.005)); b["mark_price_days_available_" + s[:3]] = int(k.notna().sum())
def path_crypto(**kw):
    R, Q = crypto(D, **kw); e = {}
    for s in Q:
        x = Q[s]; pp = D[s, "perp"]; p0 = pp.close.shift(1).fillna(pp.open); q0 = x.w / p0; e[s[:3]] = dict(days_held=int(x.on.sum()), rebalances=int((x.trade == 2).sum()), lowest_start_of_day_margin_pct=r3(100 * x.mshare.min()))
        for nm, hi in (("mark", MK[s]), ("last_trade", pp.high)):          # the exchange liquidates on the mark price
            ms = (x.mshare * p0 - (hi - p0)) / hi; h = ms <= .01; liq = p0 * (1 + x.mshare) / 1.01
            hit = q0 * (pp.close - liq) - .015 * x.w                        # margin gone at liq, coin unhedged to the close; 1.5% of value for fee and re-hedge (assumed)
            e[s[:3]][nm] = dict(margin_gone=int((ms <= 0).sum()), below_1pct=int(h.sum()), below_5pct=int((ms <= .05).sum()), dates=[str(i.date()) for i in ms.index[h]], effect_each_pct_of_pair=[r3(100 * v) for v in hit[h]])
    return dict(short(stats(R)), since_2022=stats(R, "2022-01-01")["extra"], **e)
b["crypto_25pct_drift_rule"] = path_crypto()
b["crypto_tighter_drift_0.10"] = path_crypto(drift=.10); b["crypto_split_60_40"] = path_crypto(coinshare=.60); b["crypto_split_50_50"] = path_crypto(coinshare=.50)
def path_reg(req, **kw):
    R, x = regulated(D, **kw); F = x.close; H = x.high.shift(-1); L = x["last"].shift(1, fill_value=False)
    ms = (x.mshare * F - (H - F)) / H; ms = ms[~x["last"] & x.hold & x.mshare.notna()]
    st = x.mshare[x.hold]
    return dict(short(stats(R)), since_2022=stats(R, "2022-01-01")["extra"], sessions=int(len(ms)), high_below_requirement=int((ms < req).sum()), close_below_requirement=int((st < req).sum()), margin_gone=int((ms <= 0).sum()), lowest_pct=r3(100 * ms.min()), extra_resizes=int(((x.trade == 2)).sum()))
b["regulated_as_written_vs_requirement"] = {str(int(q * 100)): path_reg(q) for q in (.4, .5, .6, 1.)}
b["regulated_resized_to_keep_requirement_split_with_25pct_buffer"] = {str(int(q * 100)): dict(coin_share=r3(1 / (1 + 1.25 * q)), **path_reg(q, coinshare=1 / (1 + 1.25 * q), margin_floor=q)) for q in (.4, .5, .6, 1.)}
A["b_margin"] = b

# (c) who pays the income
z = {}
for y in (1, .5, 0): z[f"regulated_{int(y*100)}pct_of_margin_income_kept"] = dict(all=stats(regulated(D, margin_yield=y)[0])["extra"], since_2022=stats(regulated(D, margin_yield=y)[0], "2022-01-01")["extra"])
for y in (False, True): R = crypto(D, margin_bills=y)[0]; z[f"crypto_margin_earns_{y}"] = dict(all=stats(R)["extra"], since_2022=stats(R, "2022-01-01")["extra"])
A["c_financing"] = z

# (d) concentration
def conc(R):
    x = R.ret - R.bill; T = R.days.sum() / 365; v = x.sort_values(ascending=False); k = len(x) // 10; yy = x.groupby(x.index.year).sum(); T_ = x.sum()
    return dict(total_sum_pct=r3(100 * T_), best_10pct_days_share=r3(v[:k].sum() / T_), best_1pct_share=r3(v[:len(x) // 100].sum() / T_), extra_a_year_without_best_10pct_days=r3(100 * (T_ - v[:k].sum()) / T),
                best_year=int(yy.idxmax()), best_year_share=r3(yy.max() / T_), share_2020_2021=r3(yy.loc[2020:2021].sum() / T_), extra_a_year_without_2020_2021=r3(100 * x[(x.index.year != 2020) & (x.index.year != 2021)].sum() * 365 / R.days[(R.index.year != 2020) & (R.index.year != 2021)].sum()))
A["d_concentration"] = dict(crypto=conc(C), regulated=conc(G))
prem = {}
for s in ("BTCUSDT", "ETHUSDT"): prem[s[:3] + "_funding_yearly"] = {int(k): r3(v * 36500) for k, v in P[s].f.groupby(P[s].index.year).mean().items()}
prem["futures_gap_yearly_median"] = {int(k): r3(100 * v) for k, v in GF.gap.groupby(GF.index.year).median().items()}; A["d_premium"] = prem
def nxt(R):
    q = R[R.index >= pd.Timestamp("2022-01-01", tz=R.index.tz)]; x = q.ret - q.bill; k = (q.days.cumsum() - 1e-9) // 365; Y = (x.groupby(k).sum() / q.days.groupby(k).sum() * 36500)[:4]
    Y = Y[q.days.groupby(k).sum()[:4] > 170]; m, sd = Y.mean(), Y.std(); return dict(blocks=[r3(v) for v in Y], mean=r3(m), prediction_80pct=[r3(m - 1.638 * sd * np.sqrt(1 + 1 / len(Y))), r3(m + 1.638 * sd * np.sqrt(1 + 1 / len(Y)))])
A["d_next_year"] = dict(crypto=nxt(C), regulated=nxt(G))

# (e) timing
on = {s: P[s].on.values for s in P}; o = BASE_C
def crun(onx): return pd.DataFrame(dict(ret=(1 + pd.DataFrame({s: crypto_pair(D[s, "spot"], D[s, "perp"], D[s, "fund"], D["bill"], o, on=onx[s]).ret for s in on})).cumprod().mean(axis=1).pipe(lambda e: e / e.shift(1).fillna(1.) - 1), bill=C.bill, on=0., days=1.), index=C.index)
al = crypto(D, signal="always")[0]; alr = regulated(D, signal="always")[0]
rc, rr, rc22, rr22 = [], [], [], []
for i in range(200):
    k = int(rng.integers(60, n - 60)); R = crun({s: np.roll(on[s], k) for s in on}); rc.append(stats(R)["extra"]); rc22.append(stats(R, "2022-01-01")["extra"])
    k = int(rng.integers(40, len(G) - 40)); R = regulated(D, on=np.roll(GF.hold.values, k))[0]; rr.append(stats(R)["extra"]); rr22.append(stats(R, "2022-01-01")["extra"])
def tim(base, alw, q, q22): return dict(rule=short(stats(base)), rule_2022=stats(base, "2022-01-01")["extra"], always=short(stats(alw)), always_2022=stats(alw, "2022-01-01")["extra"], random_mean=r3(np.mean(q)), random_5_95=[r3(v) for v in np.percentile(q, [5, 95])], share_random_beating_rule=r3(np.mean(np.array(q) >= stats(base)["extra"])), random_2022_mean=r3(np.mean(q22)), random_2022_5_95=[r3(v) for v in np.percentile(q22, [5, 95])], share_random_beating_rule_2022=r3(np.mean(np.array(q22) >= stats(base, "2022-01-01")["extra"])), always_by_year={k: v["extra"] for k, v in by_year(alw).items()})
A["e_timing"] = dict(crypto=tim(C, al, rc, rc22), regulated=tim(G, alr, rr, rr22))

def dif(a, b_, st="2022-01-01"):
    o_ = {}
    for nm, t in (("all", "2017-01-01"), ("since_2022", st)):
        m = np.asarray(a.index >= pd.Timestamp(t, tz=a.index.tz)); x = (a.ret - b_.ret)[m]; dd = a.days[m]; k = (dd.cumsum() - 1e-9) // 91; q = x.groupby(k).sum() / 91 * 365; o_[nm] = [r3(100 * x.sum() / dd.sum() * 365), r3(100 * q.std() / np.sqrt(len(q)))]
    return o_
A["e_rule_minus_always_mean_and_block_error"] = dict(crypto=dif(C, al), regulated=dif(G, alr))
# (f) rolling k sessions early; next contract's price at that time is not in free data, so its yearly gap is modelled
def early(k, mode):
    d = D["fut"]; F, s, last = d.close.values, d.s.values, d["last"].values; m = len(d); ends = np.flatnonzero(last); b0 = F - s; b1 = np.r_[(F - s)[1:], 0]; b1[ends - 1] = 0; b0[ends] = b1[ends] = 0
    newc = np.zeros(m, bool); newc[ends[ends + 1 < m] + 1] = True; ann = GF.gap.values
    if k:
        newc[:] = False
        for e in ends:
            if e + 1 >= m or e - k < 0: continue
            g = ann[e + 1] if mode == "first seen gap" else (GF.med.values[e - k] if GF.med.values[e - k] == GF.med.values[e - k] else ann[e + 1])
            j = np.arange(e - k, e + 1); dn = (d.exp.values[e + 1] - d.index.values[j]).astype("timedelta64[D]").astype(float)
            v = s[j] * g * dn / 365; b0[j] = v; b1[j[:-1]] = v[1:]; b1[e] = b0[e + 1]; newc[e - k] = True
            # the step into the roll session still belongs to the old contract at its traded price
            b1[e - k - 1] = F[e - k] - s[e - k]
    bl = bills_daily(D["bill"], d.index.tz_localize("UTC"), 1).values; h = GF.hold.values; E, q, held = 1., 0., False; ret = np.zeros(m); dy = np.r_[0, np.diff(d.index.values).astype("timedelta64[D]").astype(float)]
    for i in range(m - 1):
        E0 = E
        if h[i] and not held: q = .5 * E / s[i]; E -= .0015 * q * s[i]; held = True
        elif held and not h[i]: E -= .0015 * q * s[i]; held = False
        elif held:
            if newc[i]: E -= .0005 * q * s[i]
            if newc[i] or (E - q * s[i]) < .5 * q * F[i]: qn = .5 * E / s[i]; E -= .0015 * abs(qn - q) * s[i]; q = qn
        E += q * (b0[i] - b1[i]) + (E - q * s[i]) * bl[i] * dy[i + 1] / 365 - .0025 * q * s[i] * dy[i + 1] / 365 if held else E * bl[i] * dy[i + 1] / 365
        ret[i + 1] = E / E0 - 1
    return pd.DataFrame(dict(ret=ret, bill=G.bill, on=G.on, days=G.days), index=d.index)
A["f_roll"] = {f"{k} sessions early, {mo}": dict(short(stats(early(k, mo))), since_2022=stats(early(k, mo), "2022-01-01")["extra"]) for k, mo in ((0, "check, must equal the base"), (5, "first seen gap"), (5, "last known signal"))}
fee = {"standard 5 BTC": None, "micro 0.1 BTC": 3.35, "Friday-size 0.02 BTC": None}   # micro: 0.85 broker commission (reported) + 2.50 exchange fee (assumed); others not documented
size = {"standard 5 BTC": 5., "micro 0.1 BTC": .1, "Friday-size 0.02 BTC": .02}
gr = {}; x = (G.ret - G.bill); tr = GF.trade.values; S_ = GF.s.values; hold = GF.hold.values; w = GF.w.values; Tn = G.days.sum() / 365; r22 = np.asarray(G.index >= "2022-01-01")
for nm in size:
    for acct in (1e4, 2.5e4, 5e4, 1e5, 2.5e5, 1e6):
        nc = 0; frac = np.zeros(len(G)); fees = np.zeros(len(G))
        for i in range(len(G) - 1):
            if hold[i]:
                if tr[i]: old = nc; nc = np.floor(.5 * acct / (size[nm] * S_[i]) + 1e-9); fees[i] = (fee[nm] or 0) * (nc if tr[i] in (1, 3) else abs(nc - old)) / acct
                frac[i + 1] = nc * size[nm] * S_[i] / acct / w[i]
            else:
                if nc: fees[i] = (fee[nm] or 0) * nc / acct; frac[i + 1] = frac[i]      # closing cost
                nc = 0
        e = x.values * frac; ef = e - fees; p = 107000.
        gr[f"{nm}, ${int(acct):,}"] = dict(extra=r3(100 * e.sum() / Tn), since_2022=r3(100 * e[r22].sum() / (G.days[r22].sum() / 365)), share_filled_2024_25=r3(np.mean(frac[(G.index >= "2024-01-01") & (G.on.values > 0)])), since_2022_with_fixed_fees_on_top=r3(100 * ef[r22].sum() / (G.days[r22].sum() / 365)) if fee[nm] else None, contracts_at_107000=int(.5 * acct // (size[nm] * p)))
A["f_granularity"] = dict(fees_per_side=fee, unrounded=dict(extra=r3(100 * x.sum() / Tn), since_2022=r3(100 * x[r22].sum() / (G.days[r22].sum() / 365))), table=gr)

# (g) break-even loss chance a year; loss hits the whole reserve ("all") or only while a trade is open
g = {}
for nm, R in (("crypto", C), ("regulated", G)):
    for per in (None, "2022-01-01"):
        s = stats(R, per); e = s["extra"] / 100; t = s["time_in_trade"] / 100; gg = 1 + s["growth"] / 100
        g[nm + ("_since_2022" if per else "_all")] = {**{f"loss_{int(l*100)}pct_always_exposed": r3(100 * e / gg / l) for l in (1, .5)}, **{f"loss_{int(l*100)}pct_only_when_open": r3(100 * e / gg / l / t) for l in (1, .5)}}
A["g_breakeven_yearly_chance_pct"] = g

# (h) finer marking
eqd = (1 + C.ret).cumprod(); H = {}; idx = pd.date_range(C.index[0], periods=24 * n, freq="h")
legs = []
for s in P:
    sr = binance(cache, "spot", s, "1h").close.reindex(idx); sh = sr.ffill().values.reshape(n, 24); ph = binance(cache, "perp", s, "1h").close.reindex(idx).ffill().values.reshape(n, 24)
    fh = D[s, "fund"].copy(); fh.index = fh.index.floor("h"); fh = np.cumsum(fh.groupby(level=0).sum().reindex(idx).fillna(0).values.reshape(n, 24), axis=1)
    y = P[s]; s0 = D[s, "spot"].close.shift(1).reindex(C.index).bfill().values; p0 = D[s, "perp"].close.shift(1).fillna(D[s, "perp"].open).values; w = y.w.values
    e1 = (1 + y.ret).cumprod().values; e0 = np.r_[1, e1[:-1]]
    rel = w[:, None] * ((sh / s0[:, None] - 1) - (ph - p0[:, None]) / s0[:, None] + p0[:, None] / s0[:, None] * fh)
    last = e1 / e0 - 1; rel = np.where(w[:, None] > 0, rel + (last - rel[:, -1])[:, None], last[:, None] * np.arange(1, 25) / 24); legs.append(e0[:, None] * (1 + rel))
    v = legs[-1].ravel(); q = v / np.maximum.accumulate(v) - 1; H[s[:3] + "_pair"] = dict(hourly=r3(100 * q.min()), when=str(idx[q.argmin()]), daily=r3(100 * ((1 + y.ret).cumprod() / (1 + y.ret).cumprod().cummax() - 1).min()))
v = (legs[0] + legs[1]).ravel() / 2; q = v / np.maximum.accumulate(v) - 1; H["crypto_peak_before"] = str(idx[v[:q.argmin() + 1].argmax()])
near = sr.isna().rolling(7, center=True, min_periods=1).max().astype(bool).values; vv = np.where(near, np.nan, v); vv = pd.Series(vv).ffill().values; q2 = vv / np.maximum.accumulate(vv) - 1
H["crypto_without_hours_next_to_spot_outages"] = dict(hourly=r3(100 * q2.min()), when=str(idx[q2.argmin()]), peak=str(idx[vv[:q2.argmin() + 1].argmax()]), since_2022=r3(100 * (vv[np.asarray(idx >= "2022-01-01")] / np.maximum.accumulate(vv[np.asarray(idx >= "2022-01-01")]) - 1).min()))
H["crypto"] = dict(hourly=r3(100 * q.min()), when=str(idx[q.argmin()]), daily=stats(C)["worst_fall"])
v22 = v[np.asarray(idx >= "2022-01-01")]; H["crypto_since_2022"] = r3(100 * (v22 / np.maximum.accumulate(v22) - 1).min())
# futures: no free hourly prices back to 2017; add the session open (18:00 New York the evening before)
d = D["fut"]; prev = d.index.to_series().sub(pd.Timedelta(days=1)); t = (pd.DatetimeIndex(prev) + pd.Timedelta("17h")).tz_localize("America/New_York").tz_convert("UTC"); cbx = D["cb"].close
so = cbx.reindex(cbx.index.union(t)).ffill().reindex(t).values; eg = (1 + G.ret).cumprod().values; ob = d.open.values - so; b0 = (d.close - d.s).values; wS = GF.w.values / GF.s.values
mid = [eg[i] * (1 + wS[i] * (b0[i] - ob[i + 1])) if hold[i] and not d["last"].values[i] else eg[i] for i in range(len(eg) - 1)]; v = np.r_[np.ravel(np.column_stack([eg[:-1], mid])), eg[-1]]; q = v / np.maximum.accumulate(v) - 1
H["regulated"] = dict(close_and_open=r3(100 * q.min()), when=str(d.index[q.argmin() // 2].date()), close_only=stats(G)["worst_fall"]); A["h_worst_fall"] = H
json.dump(A, open(out, "w"), indent=1)
