#!/usr/bin/env python3
"""MI-1 Track C: cause labels + controls (still no forward returns). Writes label counts and minimum detectable effects."""
import os, json, warnings
import numpy as np, pandas as pd
import events as E, news as N
warnings.filterwarnings("ignore"); WM, HERE = E.WM, E.HERE
Z_GOLD = 1.5; OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)

def btc():
    e, h, p, nraw = E.btc_events(); s = np.sign(e.z)
    eu = E.minute("spot_EURUSDT"); er = np.log(eu.c.resample("1h").last()).diff(); ez = er / np.sqrt((er ** 2).rolling(720, min_periods=400).mean().shift(1))
    e["eurz"] = ez.reindex(e.index); e = e.join(N.features(e[e.index < "2025-01-25"])[["covered", "n_win", "src", "prior", "reg", "title"]])
    e["covered"] = e.covered.fillna(False).astype(bool); st = e.covered & (e.src >= 2)
    e["SCHED"] = e.rel != ""; e["FRESH"] = st & (e.prior == 0); e["REPEAT"] = st & (e.prior >= 1); e["REGUL"] = st & (e.reg == True)  # noqa: E712
    e["MACRO"] = (e.eurz * s >= 2.0)  # dollar falls while BTC rises, or the reverse
    e["INFO"] = e.SCHED | e.MACRO  # headline labels failed the quality check, so they are described but not used
    e["FORCED"] = (e.doi_q <= 0.05) & (e.imbz * s > 0); e["THIN"] = e.relv < 1.0; e["hasoi"] = e.doi_q.notna()
    e["NOID"] = ~(e.INFO | e.FORCED | e.THIN); e["s"] = s; e["half"] = np.where(e.index < "2023-01-01", 1, 2)
    e["C_absz"] = np.log(e.z.abs()); e["C_vol"] = np.log(e.sig); e["C_trend"] = s * np.sign(e.trend30); e["C_pre"] = s * e.pre24 / (e.sig * 24 ** .5)
    e["C_fund"] = s * e.fund * 1e4; e["C_dir"] = s
    for k in (1, 2, 3): e[f"C_h{k}"] = (e.index.hour // 6 == k).astype(float)
    e["C_half"] = (e.half == 2).astype(float); return e, h, p

def rd(n): return pd.read_parquet(f"{WM}/d_{n}.parquet")
def gold():
    g = rd("gld"); r = np.log(g.close).diff(); sg = np.sqrt((r ** 2).rolling(60).mean().shift(1)); z = r / sg
    X = pd.DataFrame({"s": np.log(rd("spy").close).diff(), "t": rd("tnx").close.diff(), "d": np.log(rd("dxy").close).diff()}).reindex(g.index)
    rel = E.releases(); rel["d"] = rel.t.dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize(); kind = rel.groupby("d").k.agg("+".join)
    keep, last = [], -99
    for d in z.index[z.abs() >= Z_GOLD]:
        i = g.index.get_loc(d)
        if i >= 260 and i >= last + 6 and i + 5 < len(g): keep.append(i); last = i
    R = []
    for i in keep:
        a, y = X.iloc[i - 250:i], r.iloc[i - 250:i]; ok = a.notna().all(axis=1) & y.notna(); x = X.iloc[i]
        b = np.linalg.lstsq(np.c_[np.ones(ok.sum()), a[ok]], y[ok], rcond=None)[0]
        R.append(dict(d=g.index[i], i=i, z=z.iloc[i], sig=sg.iloc[i], r=r.iloc[i], share=(b[1:] @ x.values) / r.iloc[i] if x.notna().all() else np.nan,
                      relv=np.log(g.volume.iloc[i] / g.volume.iloc[i - 60:i].median()), rel=kind.get(g.index[i], ""),
                      trend=g.close.iloc[i - 1] / g.close.iloc[i - 201:i - 1].mean() - 1, pre=np.log(g.close.iloc[i - 1] / g.close.iloc[i - 6])))
    e = pd.DataFrame(R).set_index("d"); s = np.sign(e.z); e["s"] = s
    e["SCHED"] = e.rel != ""; e["MACRO"] = e.share >= 0.5; e["INFO"] = e.SCHED | e.MACRO; e["FLOW"] = ~e.INFO & (e.relv >= 0.5); e["NOID"] = ~e.INFO & ~e.FLOW
    e["half"] = np.where(e.index < "2015-01-01", 1, 2); e["C_absz"] = np.log(e.z.abs()); e["C_vol"] = np.log(e.sig); e["C_trend"] = s * np.sign(e.trend)
    e["C_pre"] = s * e.pre / (e.sig * 5 ** .5); e["C_dir"] = s; e["C_half"] = (e.half == 2).astype(float); return e, g

def mat(e, flags):
    c = [x for x in e.columns if x.startswith("C_")]; X = e[c].astype(float); X = (X - X.mean()) / X.std().replace(0, 1)
    X = X.fillna(0); return np.c_[e[flags].astype(float).values, np.ones(len(e)), X.values]

SPEC = {"B1": ("btc", "INFO", +1, ["INFO", "FORCED", "THIN"], lambda e: e.hasoi), "B2": ("btc", "FORCED", -1, ["FORCED", "INFO", "THIN"], lambda e: e.hasoi),
        "B3": ("btc", "THIN", -1, ["THIN", "INFO", "FORCED"], lambda e: e.hasoi),
        "G1": ("gold", "INFO", +1, ["INFO", "FLOW"], lambda e: e.INFO | True), "G2": ("gold", "FLOW", -1, ["FLOW", "INFO"], lambda e: e.INFO | True)}

if __name__ == "__main__":
    b, _, _ = btc(); g, _ = gold(); o = {}
    for a, e, F in (("btc", b, ["SCHED", "FRESH", "MACRO", "INFO", "REPEAT", "REGUL", "FORCED", "THIN", "NOID"]), ("gold", g, ["SCHED", "MACRO", "INFO", "FLOW", "NOID"])):
        o[a] = {"n": len(e), "counts": {f: int(e[f].sum()) for f in F}, "h1": {f: int(e[f][e.half == 1].sum()) for f in F}, "h2": {f: int(e[f][e.half == 2].sum()) for f in F},
                "mean_abs_move_pct": float(100 * (e.z.abs() * e.sig).mean()), "sd_fwd_pct": float(100 * (e.sig * (24 if a == "btc" else 5) ** .5).mean())}
    o["btc"]["covered"] = int(b.covered.sum()); o["btc"]["hasoi"] = int(b.hasoi.sum()); o["btc"]["overlap"] = pd.crosstab(b.INFO, b.FORCED).values.tolist(); o["mde"] = {}
    for k, (a, f, sg, F, sel) in SPEC.items():
        e = (b if a == "btc" else g); e = e[sel(e)]; X = mat(e, F); se = np.sqrt(np.linalg.pinv(X.T @ X)[0, 0])
        o["mde"][k] = dict(n=len(e), n_class=int(e[f].sum()), se_sd_units=se, mde_p05=2.49 * se, mde_campaign=3.68 * se, mde_campaign_pct=3.68 * se * o[a]["sd_fwd_pct"])
    json.dump(o, open(f"{OUT}/feasibility.json", "w"), indent=1); print(json.dumps(o, indent=1))
