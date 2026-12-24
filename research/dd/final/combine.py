"""Classes by script, combined versions, luck check, frontier. PREREG.md fixes the rules. Choices left open there: chosen ideas share the money equally (average of the accounts)."""
import sys, importlib.util, glob; sys.path.insert(0, "/home/user/mint/research/dd"); from dd import *; from multiprocessing import Pool
M = real(); c = rf(M); b = account(M, mint(M)); c = c.reindex(b.index)
MECH = {"entry:STRETCH": "stretched trend", "quant:STRETCH": "stretched trend", "risk:CUSHION": "account fall", "risk:ACCT-BRAKE": "account fall", "quant:CUSHION": "money between halves", "quant:CONTRA": "money between halves", "portfolio:SPLIT-1/3": "money between halves", "risk:DOWNVOL": "volatility size", "risk:MAXVOL": "volatility size", "risk:ACCT-VOL": "volatility size", "risk:CONT": "volatility size", "quant:BSC": "volatility size", "portfolio:PUT-SPREAD-ALWAYS": "options", "portfolio:PUT-SPREAD-LARGE": "options", "portfolio:COLLAR": "options"}
def load(t):
    s = importlib.util.spec_from_file_location("c_" + t, f"{HERE}/teams/{t}/cands.py"); sys.path.insert(0, f"{HERE}/teams/{t}"); m = importlib.util.module_from_spec(s); sys.modules["c_" + t] = m; s.loader.exec_module(m); sys.path.pop(0); return dict(m.CANDS) | dict(getattr(m, "STREAMS", {}))
def one(a):
    """Everything again on the corrected gold dates; FUNDING-PARK-X on the funding really charged."""
    t, k = a; fn = load(t)[k]; R = real("actual") if k == "FUNDING-PARK-X" else M; o = full(fn, R); x = account(R, fn(R)); return f"{t}:{k}", (x if R is M else b + x - account(R, mint(R))), clean(o)
def series():
    f = f"{RAW}/dd/ideas2.parquet"
    if os.path.exists(f): return pd.read_parquet(f)
    J = [(t, k) for t in ("entry", "risk", "portfolio", "quant") for k in load(t)]
    with Pool(4) as p: Z = p.map(one, J, chunksize=1)
    json.dump({k: o for k, _, o in Z}, open(f"{HERE}/out/rescored.json", "w"), indent=1); X = pd.DataFrame({k: x for k, x, _ in Z}); X.to_parquet(f); return X
def quick(a, q, r, B=300, seed=5):
    """rpf gain and p, light version."""
    k = q.std() / a.std(); a = scale(a, r, k, 0.); j = boot(len(a), B, seed=seed); A, Q = a[j], q[j]; g = 365 * ((np.log1p(A) - np.log1p(r[j])).mean(1) / mdd(A) - (np.log1p(Q) - np.log1p(r[j])).mean(1) / mdd(Q)); return float(np.median(g)), float((g <= 0).mean())
def mech(n): return MECH.get(n, n)
def picks(X, q, r, B=300):
    S = {n: quick(X[n].values, q, r, B) for n in X}; best = {}
    for n, (g, p) in S.items():
        if g > 0 and p < .2 and (mech(n) not in best or S[best[mech(n)]][1] > p): best[mech(n)] = n
    return list(best.values()), S
def honest(X, q, r, ix, B=300):
    out = pd.Series(q, ix).copy(); L = {}
    for y in range(2019, 2026):
        past = ix < f"{y}-01-01"; now = ix.year == y; pk, _ = picks(X[past], q[past], r[past], B); L[y] = pk
        if pk: out[now] = X.loc[now, pk].mean(1)
    return out, L
def luck(seed):
    g = np.random.default_rng(seed); X = series(); q, r = b.values, c.values; n = len(q); D = X.sub(b, axis=0); D = D - D.mean(); k = g.integers(0, n - 91 + 1, n // 91 + 1); i = (k[:, None] + np.arange(91)).ravel()[:n]; Y = pd.DataFrame(D.values[i] + q[:, None], X.index, X.columns); pk, S = picks(Y, q, r, 200)
    h = n // 2; e = lambda z, s: (np.log1p(z[s]).mean() - np.log1p(r[s]).mean()) * 365 / mdd(z[s]); ok = [k for k in pk if all(e(Y[k].values, s) >= e(q, s) for s in (slice(0, h), slice(h, None)))]; gb = quick(Y[ok].mean(1).values, q, r, 200) if ok else (0., 1.); top = sorted(S, key=lambda k: -S[k][0])[:6]; g6 = quick(Y[top].mean(1).values, q, r, 200)
    v = [s[1] for s in S.values()]; return dict(n=len(pk), below20=sum(x < .2 for x in v), best_p=min(v), best_gain=max(s[0] for s in S.values()), gain=quick(Y[pk].mean(1).values, q, r, 200)[0] if pk else 0., nb=len(ok), gain_b=gb[0], six=g6[0], six_p=g6[1])
def second(t, r):
    p = r.get("panel") or {}; g = {k: v["rpf_gain"] for k, v in p.items() if isinstance(v, dict) and "rpf_gain" in v}; return g
if __name__ == "__main__":
    X = series(); q, r = b.values, c.values; R = {}; NEW = json.load(open(f"{HERE}/out/rescored.json"))
    for t in ("entry", "risk", "portfolio", "quant"):
        L = json.load(open(f"{HERE}/teams/lab/results/{t}.json"))
        for k in load(t):
            f = json.load(open(f"{HERE}/teams/{t}/results/{k.replace('/', '-')}.json")); new = NEW[f"{t}:{k}"]; F, me = new["fair"], new["metrics"]; h = F["halves_rpf"]; l = L.get(k, {}); lab = np.mean([v["d2_rpf"] for w, v in l.items() if isinstance(v, dict) and w.split()[0].isdigit() and 1 <= int(w.split()[0]) <= 10]) if l else None
            R[f"{t}:{k}"] = dict(cagr=me["cagr"], fall=me["maxdd"], sharpe=me["sharpe"], gain=F["rpf_gain"], p=F["p"], equal_return_fall=F["at_equal_return_fall"], at10=F["at_fall_10"], eqvol=F["equal_vol_gain_pts"], eqvol_se=F["equal_vol_se"], typical=F["typical_fall_equal_vol"], best=F["kept_best_months"], x2=(f if t == "portfolio" else new)["double_cost"]["rpf_gain"], late=(f if t == "portfolio" else new)["late_6h"]["rpf_gain"], first_scoring=[f["fair"]["rpf_gain"], f["fair"]["p"]], halves=[h[0][0] - h[0][1], h[1][0] - h[1][1]], second=second(t, f), lab=lab)
    n = sorted(R, key=lambda k: R[k]["p"]); m = 0
    for i, k in enumerate(n):
        v = R[k]; m = max(m, min(1, v["p"] * (len(n) - i))); v["holm"] = m; s = list(v["second"].values()); s2 = (np.mean(s) > 0) if s else False
        v["class"] = "supported" if m < .05 and v["x2"] > 0 and v["late"] > 0 and min(v["halves"]) > 0 and s2 else "promising" if v["gain"] > 0 and v["p"] < .2 and v["x2"] > 0 and min(v["halves"]) >= 0 and s2 else "harmful" if v["gain"] < 0 and v["p"] > .8 else "only holds less" if v["gain"] <= 0 and v["fall"] < metrics(b, c)["maxdd"] else "unproven"
    for k in sorted(R, key=lambda k: -R[k]["gain"]): v = R[k]; print(f"{k:28s} {v['cagr']:5.1f} {v['fall']:5.1f} gain {v['gain']:+.2f} p {v['p']:.2f} holm {v['holm']:.2f} eqret fall {v['equal_return_fall'] and round(v['equal_return_fall'][0],1)} at10 {v['at10'][0]:.1f} eqvol {v['eqvol']:+.1f} best {v['best']:.0f} x2 {v['x2']:+.2f} halves {v['halves'][0]:+.2f} {v['halves'][1]:+.2f} lab {v['lab'] if v['lab'] is None else round(v['lab'],3)} {clean(v['second'])} {v['class']}")
    pr = [k for k in R if R[k]["class"] in ("supported", "promising")]; H, chosen = honest(X, q, r, b.index); V = {"MINT": b, "Combined-P": X[pr].mean(1) if pr else b, "Honest yearly choice": H}; ex = ["entry:LONGSTATE", "entry:SPREAD", "entry:SCALE2-RE", "entry:COOL", "risk:CONT", "portfolio:INCOME-BUNDLE"]; V["All six best leads (hindsight)"] = X[ex].mean(1)
    print(pr); print(chosen); O = dict(classes=R, combined={}, chosen={str(k): v for k, v in chosen.items()})
    for k, x in V.items():
        o = {}
        for nm, s in (("2015-10 to 2025-06", slice(None)), ("2020-01 to 2025-06-26", slice("2020-01-01", "2025-06-26")), ("2019-01 to 2025-06", slice("2019", None))): o[nm] = dict(metrics=metrics(x[s], c[s]), fair=fair(x[s], b[s], c[s]) if k != "MINT" else None)
        O["combined"][k] = o; print(k, json.dumps(clean({w: (z["metrics"]["cagr"], z["metrics"]["maxdd"], z["metrics"]["sharpe"], z["fair"] and (z["fair"]["rpf_gain"], z["fair"]["p"], z["fair"]["at_equal_return_fall"], z["fair"]["typical_fall_equal_vol"], z["fair"]["equal_vol_gain_pts"])) for w, z in o.items()})))
    pd.DataFrame(V).to_parquet(f"{RAW}/dd/versions.parquet")
    six = quick(V["All six best leads (hindsight)"].values, q, r, 200); L = X["entry:LONGSTATE"]; k_ = ~np.isin(b.index.year, (2018, 2022)); O["longstate_without_2018_2022"] = fair(L[k_], b[k_], c[k_]); print("LONGSTATE without 2018, 2022", clean(O["longstate_without_2018_2022"]))
    with Pool(4) as p: Z = pd.DataFrame(p.map(luck, range(9100000, 9100120)))
    O["luck"] = dict(copies=len(Z), ideas_below_p20=Z.below20.quantile([.05, .5, .95]).tolist(), real_below_p20=sum(v["p"] < .2 and v["gain"] > 0 for v in R.values()), best_gain=Z.best_gain.quantile([.05, .5, .95]).tolist(), real_best_gain=max(v["gain"] for v in R.values()), best_p=Z.best_p.quantile([.05, .5, .95]).tolist(), real_best_p=min(v["p"] for v in R.values()), combined_gain=Z.gain.quantile([.05, .5, .95]).tolist(), promising_style=dict(count=Z.nb.quantile([.05, .5, .95]).tolist(), any=float((Z.nb > 0).mean()), gain=Z.gain_b.quantile([.05, .5, .95]).tolist()), six_best=dict(gain=Z.six.quantile([.05, .5, .95]).tolist(), p=Z.six_p.quantile([.05, .5, .95]).tolist(), share_p_as_low=float((Z.six_p <= six[1]).mean()), real=six), share_with_best_gain_at_least_real=float((Z.best_gain >= max(v["gain"] for v in R.values())).mean())); print(clean(O["luck"]))
    json.dump(clean(O), open(f"{HERE}/out/combined.json", "w"), indent=1)
