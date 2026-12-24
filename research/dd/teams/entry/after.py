"""Extra checks chosen after the 8 results were seen (PLAN.md, amendment 1)."""
import sys; sys.path.insert(0, "/home/user/mint/research/dd/teams/entry"); from cands import *
M = real(); c = rf(M); B0 = mint(M); b = account(M, B0); rng = np.random.default_rng(5); O = {k: {} for k in CANDS}
cm = pd.read_parquet(f"{RAW}/early/cm.parquet"); x = cm[cm.asset == "btc"]; x = pd.Series(x.PriceUSD.astype(float).values, pd.to_datetime(x.time.values)).dropna().sort_index(); x = x[~x.index.duplicated()]; x = x["2010-10":"2015-09-30"]; print("early Bitcoin", x.index[0], x.index[-1], len(x))
A = pd.read_parquet(f"{RAW}/income/coins.parquet"); A["date"] = pd.to_datetime(A.date); A = A[A.date < END]; P = {}
for s, g in A.groupby("s"):
    q = g.set_index("date").c.astype(float).sort_index(); q = q[~q.index.duplicated()]
    if s.startswith("BTC") or any(u in s for u in ("USDC","BUSD","TUSD","USDP","FDUSD","EUR","GBP","PAXG","DAI")) or len(q) < 400 or q.pct_change().std() < .01 or q.index.to_series().diff().dt.days.max() > 3 or q.pct_change().max() > 5: continue
    P[s] = q
print("coins", len(P)); want = lambda k, q: (lambda d: d if isinstance(d, dict) else dict(want=d))(PANEL[k](q.values, 365, "coin"))
def two(k, q): d = want(k, q); s, z = panel_base(q.values, 365, "coin"); return pd.Series(panel_ret(q.values, d.pop("want"), "coin", **d), q.index), pd.Series(panel_ret(q.values, s * z, "coin"), q.index)
def rp(a): return 365 * np.log1p(a).mean(-1) / np.maximum(mdd(a), .02)
def cmp(a, q, B=1000): ok = q.std() > 0; a = a * (q.std() / a.std()); j = boot(len(a), B); z = rp(a.values[j]) - rp(q.values[j]); return dict(rpf_gain=float(rp(a.values) - rp(q.values)), se=float(z.std()), p=float((z <= 0).mean()), equal_vol_gain=36500 * float((a - q).mean()), fall_equal_vol=[100 * float(mdd(a.values)), 100 * float(mdd(q.values))])
for k in CANDS:
    o = O[k]; a, q = two(k, x); o["early_bitcoin_2011_2015"] = cmp(a["2011":], q["2011":])
    R = [two(k, s) for s in P.values()]; L, Q = (pd.DataFrame({s: r[i] for s, r in zip(P, R)})["2018-03":] for i in (0, 1)); o["all_coins_one_account"] = cmp(L.mean(axis=1), Q.mean(axis=1)); g = []
    for s in P: u, v = L[s].dropna().values, Q[s].dropna().values; g.append(rp(u * (v.std() / u.std())) - rp(v)) if u.std() > 0 and v.std() > 0 else None
    o["all_coins_one_by_one"] = dict(coins=len(g), mean_gain=float(np.mean(g)), better_share=float(np.mean(np.array(g) > 0)))
    d = CANDS[k](M); n = account(M, d); s = np.repeat(M.days >= START, 4); m = d["wb"][s].mean() / B0["wb"][s].mean(); t = account(M, dict(wb=B0["wb"] * m, wg=B0["wg"])); f = fair(n, t, c, B=1000); fb = fair(t, b, c, B=1000); o["against_same_bitcoin_share"] = dict(share=float(m), rpf_gain=f["rpf_gain"], p=f["p"], equal_vol_gain_pts=f["equal_vol_gain_pts"], twin_fall=100 * float(mdd(t)), twin_rpf_gain_on_mint=fb["rpf_gain"])
    rat = np.where(B0["wb"] > 0, d["wb"] / np.maximum(B0["wb"], 1e-9), np.nan); rat = pd.Series(rat).ffill().fillna(1).clip(0, 3).values; e0 = account(M, dict(wb=np.minimum(B0["wb"] * rat, .85), wg=d["wg"])); h = lambda y: float((cagr(y) - cagr(c)) / mdd(y)); z = [h(account(M, dict(wb=np.minimum(B0["wb"] * np.roll(rat, int(i)), .85), wg=d["wg"]))) for i in rng.integers(360, len(rat) - 360, 200)]
    o["shifted_copies"] = dict(mint=h(b), rule=h(n), rule_from_ratio=h(e0), shifted_median=float(np.median(z)), share_of_shifted_as_good=float(np.mean(np.array(z) >= h(e0))))
    for y in (2018, 2022): i = b.index.year != y; o[f"without_{y}"] = {q: fair(n[i], b[i], c[i], B=1000)[q] for q in ("rpf_gain", "p", "equal_vol_gain_pts")}
    r = json.load(open(f"{HERE}/teams/entry/results/{k}.json")); r["after_looking"] = clean(o); put("entry", k, r); print("\n" + k); [print("  ", q, clean(v)) for q, v in o.items()]
