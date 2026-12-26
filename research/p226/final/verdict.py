"""One verdict and one ranking for all 226 entries, by script. usage: verdict.py  -> out/verdicts.json"""
import glob, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..")); from bench import *
from bench import _sums
m = pd.read_csv(f"{H}/../out/master.csv"); E = {}
for f in glob.glob(f"{H}/../teams/*/entries/*.json"): e = json.load(open(f)); E[e["code"]] = e
assert set(E) == set(m.Code) and len(m) == 226; OV = json.load(open(f"{H}/overrides.json")) if os.path.exists(f"{H}/overrides.json") else {}
INSIDE = {"SPLIT1", "GOLD-MA", "TM-BTC1M", "REV1-STATE", "S2-V1", "TM-CARRY", "CARRY-K8"}; ZONE = ("1 Confirmed improvement", "2 Promising historical improvement", "3 Small potential improvement", "4 Useful risk or forecasting capability", "5 Inconclusive", "6 Data-blocked", "7 Genuinely rejected")
M = mint()["best"]; R = []
for q in m.itertuples():
    e = E[q.Code]; r = dict(e.get("real") or {}); f = e.get("forecast") or {}; note = []; fp = f.get("p"); D_ = None; p = f"{RAW}/p226/{q.Code}.parquet"
    if os.path.exists(p) and r.get("window"):
        s = pd.read_parquet(p).r; s = s[r["window"][0]:r["window"][1]].dropna(); b = M.reindex(s.index).fillna(0); d = s - b; ratio = float(d.std() / b.std()); mult = r.get("over_twin") is not None
        if not mult and ratio > .25 and q.Code not in OV.get("keep_size", []):
            k = .2 / ratio; g = gain(b, b + d * k); old = r["eq_pp"]; r["first_eq_pp"] = old; r.update(eq_pp=g["gain"], se=g["se"], lo=g["lo"], hi=g["hi"], p=g["p"], raw_pp=36500 * float(d.mean()) * k, worst_fall_new=100 * drawdown(b + d * k), added_risk=ratio)
            for c in ("x2cost_pp", "late_pp", "without_best_year_pp"):
                if r.get(c) is not None: r[c] = r["eq_pp"] + (r[c] - old) * k
            r["chance_of_seeing"] = {f"+{a}": power(a, g["se"]) for a in (.1, .5, 1, 2, 3, 5)}; r["chance_of_seeing_own_size"] = power(max(g["gain"], 0), g["se"]); note.append(f"Size cut to the planned 20% of risk (it had {100 * ratio:.0f}%; first number {old:+.2f}).")
    if q.Code in OV.get("real", {}): r.update(OV["real"][q.Code]["set"]); note.append(OV["real"][q.Code]["why"])
    v, se, lo, hi = (r.get(k) for k in ("eq_pp", "se", "lo", "hi")); inside = q.Code in INSIDE; a = r.get("ablation")
    if inside and a: v, se, lo, hi = a.get("gain_pp"), a.get("se"), a.get("lo"), a.get("hi")
    rob = [r.get(c) for c in ("x2cost_pp", "late_pp", "without_best_year_pp") if r.get(c) is not None] if not (inside and a) else [a[c] for c in ("x2cost_pp", "late_pp", "without_best_year_pp") if a.get(c) is not None]
    x2 = (a or {}).get("x2cost_pp") if inside and a else r.get("x2cost_pp"); traded = se is not None and se > 1e-6
    per = [z.get("value") for z in (f.get("periods") or []) if z.get("value") is not None]; cap = fp is not None and fp < .05 and len(per) >= 2 and all(z > 0 for z in per)
    blocked = bool(e.get("blocker")) and v is None
    if traded and lo is not None and lo > 0 and all(z > 0 for z in rob): c = 1
    elif traded and 0 < v <= 3 and (x2 is None or x2 > 0): c = 2
    elif cap: c = 3
    elif blocked and not cap: c = 5
    elif traded and hi <= 0: c = 6
    elif v is None and fp is not None and f.get("hi") is not None and f["hi"] <= 0: c = 6
    else: c = 4
    first = c
    if c == 6 and fp is not None and fp < .5: c = 4; note.append("Fails in its original use, but the forecast points the right way.")
    if q.Code in OV.get("verdict", {}): c = OV["verdict"][q.Code]["zone"] - 1; note.append(OV["verdict"][q.Code]["why"])
    if inside: note.append("Already inside the best MINT: 0 extra. The number shown is MINT with against without it.")
    if not traded and v is not None: note.append("Nothing traded, so nothing was measured.")
    strict = "rejected" if traded and hi < 1 and power(1., se) >= .5 else "not rejected"
    R.append(dict(code=q.Code, team=q.team, study=q.Study, family=q.Family, idea=q.Investigation, old=q[5], zone=ZONE[c], first_rule_zone=ZONE[first], strict_old_rule=strict, gain=v, se=se, lo=lo, hi=hi, p=(a or r).get("p") if inside and a else r.get("p"), x2=x2, rob=rob, forecast_p=fp, capability=cap, inside=inside, traded=traded, real=r, note=" ".join(note), evidence=e.get("evidence_level")))
# corrections for many tests, and shrinking
T = pd.DataFrame(R); k = T.traded & T.p.notna(); o = T[k].sort_values("p"); n = len(o); T.loc[o.index, "holm"] = np.minimum(1, np.maximum.accumulate(o.p.values * (n - np.arange(n)))); T.loc[o.index, "fdr"] = np.minimum(1, np.minimum.accumulate((o.p.values * n / np.arange(1, n + 1))[::-1])[::-1])
g = T.traded & T.gain.notna(); y, s = T.gain[g].values.astype(float), np.maximum(T.se[g].values.astype(float), .05)    # true gains follow a t curve with 5 degrees of freedom; result = truth + normal error (review b, item 4)
X = np.linspace(-20, 12, 3201); L = st.norm.pdf((y[:, None] - X) / s[:, None]) / s[:, None]; best_ = max(((float(np.log(L @ (lambda w: w / w.sum())(st.t.pdf((X - mu) / tau, 5))).sum()), mu, tau) for mu in np.arange(-2.5, 1.01, .1) for tau in np.arange(.2, 3.01, .1)))
_, mu, tau = best_; W = st.t.pdf((X - mu) / tau, 5) * L; W /= W.sum(1, keepdims=True); T.loc[g, "shrunk"] = W @ X; T.loc[g, "chance_positive"] = W[:, X > 0].sum(1); T.loc[g, "shrunk_se"] = np.sqrt(W @ X ** 2 - (W @ X) ** 2)
fk = T.forecast_p.notna(); o2 = T[fk].sort_values("forecast_p"); n2 = len(o2); T.loc[o2.index, "forecast_fdr"] = np.minimum(1, np.minimum.accumulate((o2.forecast_p.values.astype(float) * n2 / np.arange(1, n2 + 1))[::-1])[::-1]); T.loc[o2.index, "forecast_holm"] = np.minimum(1, np.maximum.accumulate(o2.forecast_p.values.astype(float) * (n2 - np.arange(n2))))
O = dict(prior=dict(average=float(mu), spread=float(tau), entries=int(g.sum())), tests=n, zones={z: int((T.zone == z).sum()) for z in ZONE}, zones_first_rule={z: int((T.first_rule_zone == z).sum()) for z in ZONE}, strict_old_rule_rejected=int((T.strict_old_rule == "rejected").sum()), forecast_tests=n2, forecast_holm_pass=T.code[T.forecast_holm < .05].tolist(), forecast_fdr_pass=T.code[T.forecast_fdr < .10].tolist(), holm_pass=T.code[T.holm < .05].tolist(), fdr_pass=T.code[T.fdr < .10].tolist(), positive=int((T.gain[g] > 0).sum()), rows=T.to_dict("records"))
json.dump(clean(O), open(f"{H}/../out/verdicts.json", "w"), indent=1); print({k: v for k, v in O.items() if k != "rows"}); pd.set_option("display.width", 220); pd.set_option("display.max_rows", 300)
print(T[T.zone.str[0].isin(list("1234"))].sort_values(["zone", "gain"], ascending=[True, False])[["code", "zone", "gain", "se", "lo", "x2", "forecast_p", "shrunk", "chance_positive", "holm", "inside"]].assign(zone=lambda d: d.zone.str[0]).round(2).to_string()); print(T[T.zone.str[0] == "6"].code.tolist(), T[T.zone.str[0] == "7"].code.tolist()); print(T[T.note.str.contains("Size cut")][["code", "gain", "note"]].to_string())
