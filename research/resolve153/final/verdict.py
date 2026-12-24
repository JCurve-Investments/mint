"""One class for each of the 153 ideas from the entry files, by the rules of PREREG.md. usage: verdict.py -> out/verdicts.json
The teams' structured numbers decide; final/overrides.json holds rulings with a reason (audit corrections)."""
import glob, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f"{H}/.."); import res; from res import np, pd, st; b = res.b
m = pd.read_csv(f"{H}/../out/master.csv"); E = {}
for f in glob.glob(f"{H}/../teams/*/entries/*.json"): e = json.load(open(f)); E[e["code"]] = e
assert set(E) == set(m.code) and len(m) == 153
OV = json.load(open(f"{H}/overrides.json")) if os.path.exists(f"{H}/overrides.json") else {}
A = {a["code"]: a for f in glob.glob(f"{H}/../teams/*/assignment.json") for a in json.load(open(f))}
INSIDE = {"TM-BTC1M", "REV1-STATE", "TM-CARRY", "CARRY-K8"}; UNIT = 2.8       # points a year per unit of reward for risk at 20% of MINT's risk
D = lambda x: x if isinstance(x, dict) else {}
R = []
for q in m.itertuples():
    e = E[q.code]; a = A[q.code]; o = dict(D(e.get("own"))); o.update(OV.get("own", {}).get(q.code, {})); p = D(e.get("pooled")); c = D(e.get("comparison")); z = D(e.get("equivalence")); g, s, lo, hi, x2 = (o.get(k) for k in ("eq_pp", "se", "lo", "hi", "x2cost_pp")); src = "this study"
    if g is None or s is None or s < 1e-6:                                         # nothing traded in the new form: fall back on the measured original use
        g, s, lo, hi, x2 = a["p226_gain"], a["p226_se"], a["p226_lo"], a["p226_hi"], a["p226_doubled_cost"]; src = "Project 226, original use"
    cost_ok = x2 is None or x2 >= 0
    if p.get("sr") is not None and p.get("se"): x, xs, ev = p["sr"], p["se"], "own history and new markets"
    elif s: x, xs, ev = g / UNIT, s / UNIT, "own history"
    else: x, xs, ev = None, None, "none"
    R.append(dict(code=q.code, team=q.team, family=q.family, idea=q.idea, proposed=int(e["class_proposed"]), gain=g, se=s, lo=lo, hi=hi, x2=x2, gross=o.get("gross_pp"), source=src, cost_ok=cost_ok, x=x, xs=xs, evidence=ev, cmp_hi=c.get("hi"), eq_below=z.get("below"), inside=q.code in INSIDE, reason=e["class_reason"], p226_gain=a["p226_gain"], p226_se=a["p226_se"], confirm_p=D(e.get("confirm")).get("p")))
T = pd.DataFrame(R)
k = T.x.notna() & (T["xs"] > 0); y, s = T.x[k].values.astype(float), np.maximum(T["xs"][k].values.astype(float), .02); X = np.linspace(-6, 6, 4801); L = st.norm.pdf((y[:, None] - X) / s[:, None]) / s[:, None]
fit = max(((float(np.log(L @ (lambda w: w / w.sum())(st.t.pdf((X - mu) / tau, 5))).sum()), mu, tau) for mu in np.arange(-1., .51, .05) for tau in np.arange(.05, 1.5, .05))); _, mu, tau = fit; W = st.t.pdf((X - mu) / tau, 5) * L; W /= W.sum(1, keepdims=True)
T.loc[k, "shrunk_sr"] = W @ X; T.loc[k, "chance"] = W[:, X > 0].sum(1); T["chance_unshrunk"] = np.where(k, st.norm.cdf(T.x.astype(float) / T["xs"].astype(float)), np.nan)
# shrunk gain in points: the same on the money scale
k2 = T.gain.notna() & (T.se.fillna(0) > 1e-6); y, s = T.gain[k2].values.astype(float), np.maximum(T.se[k2].values.astype(float), .05); X2 = np.linspace(-20, 12, 3201); L = st.norm.pdf((y[:, None] - X2) / s[:, None]) / s[:, None]
f2 = max(((float(np.log(L @ (lambda w: w / w.sum())(st.t.pdf((X2 - m_) / t_, 5))).sum()), m_, t_) for m_ in np.arange(-3, 1.01, .1) for t_ in np.arange(.2, 3.01, .1))); W2 = st.t.pdf((X2 - f2[1]) / f2[2], 5) * L; W2 /= W2.sum(1, keepdims=True); T.loc[k2, "shrunk_gain"] = W2 @ X2
cls, why = [], []
for r in T.itertuples():
    c, w = r.proposed, ""; ok2 = r.gain is not None and (r.gain > 0 or r.inside) and r.cost_ok and r.chance >= .8
    if c == 2 and not ok2: c, w = 5, f"The rule for class 2 asks for a gain above 0, also at doubled costs, and an 80% chance after shrinking; here {100 * r.chance:.0f}%."
    if c == 5 and ok2: w = f"Meets the numbers of class 2 (chance {100 * r.chance:.0f}%), looked at by hand."
    if r.code in OV.get("class", {}): c, w = OV["class"][r.code]["class"], OV["class"][r.code]["why"]
    cls.append(c); why.append(w)
T["cls"], T["ruling"] = cls, why; T["note"] = [" ".join(filter(None, (OV.get("notes", {}).get(c), OV.get("own_why", {}).get(c)))) for c in T.code]
f = T.confirm_p.notna(); q = T[f].copy(); q["confirm_p"] = pd.to_numeric(q.confirm_p, errors="coerce"); q = q.dropna(subset=["confirm_p"]).sort_values("confirm_p"); n = len(q); T.loc[q.index, "confirm_holm"] = np.minimum(1, np.maximum.accumulate(q.confirm_p.values * (n - np.arange(n))))
O = dict(classes={str(i): int((T.cls == i).sum()) for i in range(1, 6)}, prior_sr=[float(mu), float(tau)], prior_gain=[float(f2[1]), float(f2[2])], confirmatory=n, rows=json.loads(T.to_json(orient="records")))
json.dump(b.clean(O), open(f"{H}/../out/verdicts.json", "w"), indent=1); pd.set_option("display.width", 220); pd.set_option("display.max_rows", 200)
print({i: v for i, v in O.items() if i != "rows"}); print(T[(T.proposed == 2) | (T.cls == 2) | ((T.chance >= .75) & T.cost_ok & (T.gain > 0))][["code", "proposed", "cls", "gain", "se", "x2", "x", "xs", "chance", "chance_unshrunk", "shrunk_gain", "ruling"]].round(2).to_string()); print(q[["code"]].assign(p=q.confirm_p, holm=T.confirm_holm[q.index]).head(14).to_string())
