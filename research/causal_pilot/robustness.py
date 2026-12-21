"""Pre-registered sections B and C of PREREG.md (FOMC-CAUSAL-VAL-1)."""
import json, os, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import replicate as R

HERE = R.HERE; d21 = pd.Timestamp("2021-01-01").date()
def row(r): return {k: (round(r[k]["brier"], 5) if isinstance(r.get(k), dict) else r[k]) for k in ("n_train", "n_test", "market", "raw", "split")} | \
    {"hit": round(r["split"]["hit"], 3), "net_pct": round(r["split"]["net"] * 100, 3), "ci_split_raw": [round(x, 4) for x in r["ci_brier_split_minus_raw"][:2]],
     "ci_split_mkt": [round(x, 4) for x in r["ci_brier_split_minus_market"][:2]], "p_raw": r["p_split_better_raw"], "p_mkt": r["p_split_better_market"]}

def main():
    e = R.events(); gold = R.load_yahoo("yahoo_GCF.csv"); out = {"B": {}, "C": {}}
    base_rows = R.daily_rows(e, gold, 5)
    out["B"]["baseline"] = row(R.evaluate(base_rows, d21)[0])
    out["B"]["feature_day_before"] = row(R.evaluate(R.daily_rows(e, gold, 5, before=True), d21)[0])
    for c in (0.01, 1.0):
        R.CFG["C"] = c; out["B"][f"C={c}"] = row(R.evaluate(base_rows, d21)[0])
    R.CFG["C"] = 0.1
    out["B"]["pit_bug_dating"] = row(R.evaluate(R.daily_rows(e, R.load_yahoo("yahoo_GCF.csv", "pit_bug"), 5), d21)[0])
    for h in (3, 4, 6, 7): out["B"][f"exit_{h}s"] = row(R.evaluate(R.daily_rows(e, gold, h), d21)[0])
    # placebo: random policy/info labels, same number of policy events per train/test sample
    tr = base_rows[base_rows.date < d21]; te = base_rows[base_rows.date >= d21]
    def gain(trx, tex):
        y = tex.y.values
        pr = R.fit_predict(trx, tex, R.FEATS["raw"]); ps = R.fit_predict(trx, tex, R.FEATS["split"])
        return np.mean((pr - y) ** 2) - np.mean((ps - y) ** 2)
    real = gain(tr, te); rng = np.random.default_rng(7); g = []
    def relabel(df):
        pol = (df.mp != 0).values.copy(); rng.shuffle(pol)
        return df.assign(mp=np.where(pol, df.rate, 0.0), cbi=np.where(pol, 0.0, df.rate))
    for _ in range(2000): g.append(gain(relabel(tr), relabel(te)))
    out["B"]["placebo"] = {"real_gain": round(real, 5), "share_placebo_ge_real": float(np.mean(np.array(g) >= real)), "placebo_median": round(float(np.median(g)), 5)}
    # C: earlier era
    ee = R.events("2001-01-01", "2014-12-31"); d08 = pd.Timestamp("2008-01-01").date()
    for h in (5, 1):
        r, tex = R.evaluate(R.daily_rows(ee, gold, h), d08); out["C"][f"Gold {h}s"] = row(r)
    ps = [max(out["C"][k]["p_raw"], out["C"][k]["p_mkt"]) for k in ("Gold 5s", "Gold 1s")]
    out["C"]["holm"] = dict(zip(("Gold 5s", "Gold 1s"), R.holm(ps)))
    out["C"]["pass_H_C1"] = out["C"]["holm"]["Gold 5s"] < 0.05
    json.dump(out, open(os.path.join(HERE, "out", "robustness.json"), "w"), indent=1, default=str)
    for sec in ("B", "C"):
        for k, v in out[sec].items(): print(sec, k, v)

if __name__ == "__main__": main()
