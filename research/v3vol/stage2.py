#!/usr/bin/env python3
"""V3-VOL stage 2 (PREREG.md addendum B): exploratory family of 4, scored only on windows no earlier test scored.
Run: python3 research/v3vol/stage2.py -> research/v3vol/out/stage2.json"""
import os, sys, json, math, datetime as dt
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import study as S  # noqa: E402
C = S.C

WIN = {"gold": (dt.date(2009, 7, 1), dt.date(2012, 12, 31)), "btc": (dt.date(2018, 6, 1), dt.date(2019, 12, 31))}


def b2(A, extra=None, ok=None):
    r = A.r; r2 = r ** 2
    X = S.har_level(np.sqrt(A.pk_raw))
    if extra is not None:
        X = np.c_[X, extra]
    okk = np.isfinite(r) & np.isfinite(X).all(1)
    if ok is not None:
        okk &= ok
    return S.walk_level(X, np.abs(r), r2, okk, h=1), okk


def run():
    res = {}
    G = S.Asset("gold").build_terms()
    gvz_sigma = np.exp(G.terms["C3"][:, 0] / 2)  # = GVZ/100/sqrt(252)
    ok_g = np.isfinite(gvz_sigma)
    fb, _ = b2(G, ok=ok_g)
    fa, _ = b2(G, extra=gvz_sigma, ok=ok_g)
    ew = S.ewma(G.r)
    c3 = S.models_for(G, which={"C3"})["C3"][0]
    fb_all, _ = b2(G)
    tests = {
        "S1": ("gold", fb, fa, "B2", "B2+GVZ"),
        "S2": ("gold", np.where(ok_g, ew, np.nan), fa, "B0_ewma20", "B2+GVZ"),
        "S4": ("gold", fb_all, (fb_all + c3) / 2, "B2", "avg(B2,C3)"),
    }
    B = S.Asset("btc").build_terms()
    fbb, _ = b2(B)
    c1 = S.models_for(B, which={"C1"})["C1"][0]
    tests["S3"] = ("btc", fbb, (fbb + c1) / 2, "B2", "avg(B2,C1)")
    for k in ("S1", "S2", "S3", "S4"):
        a, f0, f1, l0, l1 = tests[k]
        A = G if a == "gold" else B
        w0, w1 = WIN[a]
        msk = np.array([w0 <= d <= w1 for d in A.days])
        o = S.score(A, np.where(msk, f0, np.nan), np.where(msk, f1, np.nan), l0, l1, start=w0)[0]
        o["asset"] = a
        res[k] = o
        print(k, a, l0, "vs", l1, o["n"], o["first"], o["last"], f"gain {o['gain']:+.4f} p {o['p']:.4f}", flush=True)
    adj = C.holm({k: v["p"] for k, v in res.items()})
    for k in res:
        res[k]["p_holm"] = adj[k]; res[k]["pass"] = bool(adj[k] < 0.05)
    json.dump(dict(prereg="research/v3vol/PREREG.md addendum B", family_size=4, windows={a: [str(x) for x in w] for a, w in WIN.items()},
                   results=res), open(os.path.join(S.OUT, "stage2.json"), "w"), indent=1)
    print({k: (round(v["p_holm"], 4), v["pass"]) for k, v in res.items()})


if __name__ == "__main__":
    run()
