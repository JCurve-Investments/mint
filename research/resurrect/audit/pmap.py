"""RESURRECT-1 audit: map of the registered p-values of all MINT studies. Kinds: change (money, a change of a MINT book against the unchanged book), stream (money, an idea alone against zero), forecast, other."""
import json, os, re, subprocess, sys
import numpy as np, pandas as pd
from scipy import stats as st
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
REPO = "/home/user/mint"; B = "origin/claude/project-thread-"; ROWS = []; CACHE = {}
def git(*a): return subprocess.run(["git", "-C", REPO, *a], capture_output=True).stdout.decode()
def load(br, p):
    if (br, p) not in CACHE:
        s = git("show", ("origin/chal" if br == "chal" else B + br) + ":research/" + p)
        if not s: raise FileNotFoundError(f"{br}:{p}")
        CACHE[br, p] = json.loads(s)
    return CACHE[br, p]
def at(o, k):
    for x in [q for q in k.split("|") if q]: o = o[int(x)] if isinstance(o, list) else o[x]
    return o
def siblings(study_dir, br, p):
    """gain and error stored beside the same p-value in the study's own files (points a year)."""
    key = (br, study_dir)
    if key not in SIB:
        L = []
        for f in [x for x in git("ls-tree", "-r", "--name-only", ("origin/chal" if br == "chal" else B + br), "research/" + study_dir).split("\n") if x.endswith(".json") and "holm" not in x]:
            try: o = load(br, f[9:])
            except Exception: continue
            def walk(v):
                if isinstance(v, dict):
                    if all(isinstance(v.get(q), (int, float)) for q in ("p", "gain", "se")) and v["se"] > 0: L.append((v["p"], v["gain"], v["se"]))
                    for x in v.values(): walk(x)
                elif isinstance(v, list): [walk(x) for x in v[:300]]
            walk(o)
        SIB[key] = L
    for q, g, s in SIB[key]:
        if abs(q - p) < 6e-5: return g, s
    return None, None
SIB = {}
def add(study, br, file, test, p, kind, note="", gain=None, se=None, sib=None):
    p = float(p); d = "undirected" not in note
    if gain is None and sib and kind == "change": gain, se = siblings(sib, br, p)
    ROWS.append(dict(study=study, test=test, p=p, kind=kind, directed=d, gain=gain, se=se, note=note, source=f"{br}:research/{file}"))
def holm(study, br, file, kinds, sib=None, sub=None):
    """kinds: {kind: 'name name ...'}; every test in the file must be named."""
    o = load(br, file); o = o[sub] if sub else o; m = {n: k for k, v in kinds.items() for n in v.split(";")}
    for t, v in o.items():
        if t not in m: raise KeyError(f"{study} {t}")
        if m[t] == "skip": continue
        add(study, br, file, t, v[0] if isinstance(v, list) else v["p"], m[t], sib=sib)
def pick(study, br, file, spec, path="", key="p", note="", pre=""):
    """spec: {kind: 'k1;k2'} relative to path."""
    o = at(load(br, file), path)
    for kind, ks in spec.items():
        for k in ks.split(";"): v = at(o, k); v = v if isinstance(v, (int, float)) else v[key]; add(study, br, file, pre + k.replace("|", " "), v, kind, note)
def signed(study, br, file, path, items, kind, key, name, pre=""):
    """Two-sided p turned into one-sided by the sign of the effect."""
    for v in at(load(br, file), path):
        if items(v): add(study, br, file, pre + v[name], v["p"] / 2 if v[key] > 0 else 1 - v["p"] / 2, kind, "two-sided p converted by sign")


def collect():
    R = "1h8l8y"; T = "2rwvad"; H = "2s4rjn"
    # early studies
    p = load("chal", "intel/stage6/results.json")["primary"]
    for k, v in p.items(): add("STAGE-6 history", "chal", "intel/stage6/results.json", k, (v.get("later_half") or v)["p"], "forecast")
    p = load("2sv2g7", "intel/stage6/results_gpr.json")["primary"]
    for k, v in p.items():
        if k not in load("chal", "intel/stage6/results.json")["primary"]: add("STAGE-6 history", "2sv2g7", "intel/stage6/results_gpr.json", k, (v.get("later_half") or v)["p"], "forecast")
    # left out: Trade gates (15), Unified weights (1), Reader 1 (6) and Reader 2 (9). They score MINT's live messages and forecasts of late 2026, which this audit may not use.
    for a in ("btc", "gold"):
        for s in ("comparisons", "factors"): signed("Time machine", "chal", "timemachine/study.json", f"{a}|{s}", lambda v: True, "change", "alpha_pct", "label", a + " ")
    s = load("1d7oe9", "v2/p1/out/shock.json"); [add("V2 shock", "1d7oe9", "v2/p1/out/shock.json", k, v["p"], "stream" if "mean_net_5s" in v else "forecast") for g in ("direction", "magnitude") for k, v in s[g].items() if "p" in v]
    [add("V2 volatility", "1d7oe9", "v2/p1/out/vol.json", k, v["p"], "forecast") for k, v in load("1d7oe9", "v2/p1/out/vol.json")["results"].items() if "p" in v]
    for a in ("btc", "gold"): pick("V2 phase 2", "1d7oe9", "v2/p2/out/phase2.json", {"change": "G1;G4"}, f"results|{a}|gates", "p_one_sided", pre=a + " "); pick("V2 phase 2", "1d7oe9", "v2/p2/out/phase2.json", {"stream": "G3"}, f"results|{a}|gates", "p_one_sided", pre=a + " ")
    [add("REVERSE", "8jrmvn", f"reverse/out/{f}.json", v["id"], v["p"], "change" if v["id"][:2] in ("U1", "U2") else "forecast") for f in ("rev1_results", "rev2_results") for v in load("8jrmvn", f"reverse/out/{f}.json")["tests"]]
    [add("DIRECTION", "ft6fta", "direction/out/dir1.json", k, v["p_shift"], "forecast") for k, v in load("ft6fta", "direction/out/dir1.json")["tests"].items()]; pick("DIRECTION", "ft6fta", "direction/out/dir2.json", {"forecast": "T1;T2"}, key="p_shift")
    pick("FLOWGOLD", "wxv1nr", "flowgold/out/fg1_btc_results.json", {"forecast": "T1|eval;tests|M1;tests|M2;tests|M3;tests|M4;tests|M4G"}); pick("FLOWGOLD", "wxv1nr", "flowgold/out/fg1_gold_results_lag7.json", {"forecast": "G1;G2;G3;G4;G5;G6"}, "tests"); pick("FLOWGOLD", "wxv1nr", "flowgold/out/fg1_funding_results.json", {"stream": "eval_2023_25H1"})
    pick("CARRY-2", "ee9zkn", "hybrid/carry/out/results_btc.json", {"change": "K1;K2;K3;K4;K5;K6;K7"}, "tests", "p_one_sided")
    pick("ANTICIPATION", "egg5ej", "hybrid/anticipation/out/results_ant1.json", {"forecast": "A1|CPI;A1|CORE;A1|NFP;A2|btc;A2|gold;A3|btc;A3|gold", "stream": "A4|btc;A4|gold"})
    pick("OPTIONS (positions)", "x4xtlq", "hybrid/options/out/results_w28.json", {"forecast": "T1;T2;T4", "stream": "T3"})
    pick("HYBRID quant", H, "hybrid/quant/out/verdicts.json", {"forecast": "btc|H1;btc|H2-4h;btc|H2-8h;btc|H2-12h;btc|H2d;btc|H3;btc|H4;btc|H6;gold|H1;gold|H3;gold|H6"})
    for a in ("btc", "gold"): pick("HYBRID engine", H, f"hybrid/engine/out/final_{a}.json", {"change": "gates_prereg|G1;gates_run|G1_HYB_vs_QNT;gates_run|G2_HYB_vs_HYBF"}, key="p_one_sided", pre=a + " ")
    pick("HYBRID engine", H, "hybrid/engine/out/hyb2_options_btc.json", {"change": "HYBF;HYB"})
    for a, ks in (("btc", "U3;U3ML"), ("gold", "U3ML")): pick("V3 unified", H, "v3/unified/out/u3.json", {"change": ks}, f"results|{a}|gates|U1", "p_one_sided", pre=a + " ")
    pick("BREAKTHROUGH", "c02dwl", "breakthrough/out/brk1_results.json", {"forecast": "S1;S2;S3b;S3g;S4", "change": "S5"}); pick("BREAKTHROUGH", "c02dwl", "breakthrough/out/brk2_results.json", {"forecast": "F1;F2;F3"})
    pick("Decision study", H, "missing_intel/decision/results.json", {"change": "E1;E2", "forecast": "E3;E4"}, "confirmatory", "p_raw_one_sided")
    [add("Payoff study", H, "missing_intel/math/results.json", k, v["p_raw_one_sided"], "change") for k, v in load(H, "missing_intel/math/results.json")["confirmatory_tests"].items()]
    pick("Missing information", H, "missing_intel/missing_info/results.json", {"stream": "D1;D4;D5", "change": "D2;D6", "forecast": "D3"}, "tests")
    pick("Why moved", H, "missing_intel/why_moved/results.json", {"forecast": "B1;B2;B3;G1;G2", "stream": "B4;G3"}, "tests", "p_raw"); pick("Why moved", H, "missing_intel/why_moved_panel/results.json", {"forecast": "P1;P2"}, "tests", "p_raw")
    [add("Causal pilot", H, "causal_pilot/out/replicate.json", k, v["p_split_better_raw"], "forecast") for k, v in load(H, "causal_pilot/out/replicate.json")["results"].items()]
    [add("Magnitude", "gfxqcj", "v3/magnitude/out/results.json", k, v["p"], "forecast") for k, v in load("gfxqcj", "v3/magnitude/out/results.json")["gate"].items()]; pick("Magnitude", "gfxqcj", "v3/magnitude/out/results.json", {"forecast": "mag1b|test"})
    [add("V3 volatility", "oy4oqu", f"v3vol/out/{f}.json", k, v["p"], "forecast") for f in ("results", "stage2") for k, v in load("oy4oqu", f"v3vol/out/{f}.json")["results"].items() if isinstance(v, dict) and "p" in v]
    pick("VOLOPT", "mqm673", "volopt/out/results.json", {"stream": "P1;P4;P5;P6;P9;P10", "change": "P2;P3", "forecast": "P7;P8"}, "primary")
    # the ideal line
    o = load(R, "ideal/breadth/out/breadth1.json"); add("BREADTH", R, "ideal/breadth/out/breadth1.json", "breadth", o["p"], "change", sib="ideal/breadth")
    for m in ("M1", "M2"): add("CLONE-1", "hva7w3", "ideal/clones/out/exam_real.json", m, at(load("hva7w3", "ideal/clones/out/exam_real.json"), f"E3|{m}")["p"], "change")
    for f, k in (("coins", ""), ("exam", "marks"), ("exam2", "marks")): add("CLONE-2 size", "hva7w3", f"ideal/clones/size/out/{f}.json", f, at(load("hva7w3", f"ideal/clones/size/out/{f}.json"), k)["p"], "change")
    f = "ideal/filter/out/filter1_try2.json"; [add("FILTER-1", R, f, v["asset"] + " " + v["clue"], v["p"], "forecast", "two-sided, no predicted direction: undirected") for v in load(R, f)["clues"]]
    for f in ("filter1", "filter1_try2"): [add("FILTER-1", R, f"ideal/filter/out/{f}.json", v["asset"] + " " + v["filter"] + " " + f[-4:], v["p"], "forecast") for v in load(R, f"ideal/filter/out/{f}.json")["filters"]]
    [add("MARKETS-1", R, "ideal/markets/out/markets1.json", v["group"] + " " + v["sign"], v["p"], "forecast") for v in load(R, "ideal/markets/out/markets1.json")]
    [add("NEWS-1", R, "ideal/news/out/news1.json", v["asset"] + " " + v["reader"], v["p"], "forecast") for v in load(R, "ideal/news/out/news1.json")["tests"]]
    [add("ROOTS backfill", R, "ideal/roots/backfill.json", f"{v['clue']} {v['asset']} {v['days']}d", v["p"], "forecast", "two-sided, no predicted direction: undirected") for v in load(R, "ideal/roots/backfill.json")["tests"]]
    [add("SCALE", R, "ideal/scale/out/scale1.json", k, v["p"], "change", gain=v["gain"], se=v["se"]) for k, v in load(R, "ideal/scale/out/scale1.json")["tests"].items()]; [add("SCALE", R, "ideal/scale2/out/scale2.json", k, load(R, "ideal/scale2/out/scale2.json")[k]["p"], "change", sib="ideal/scale2") for k in ("SCALE-2", "SCALE-3")]
    add("SPLIT-1", R, "ideal/split/out/split1.json", "split", load(R, "ideal/split/out/split1.json")["p"], "change", sib="ideal/split")
    # 23 December
    holm("EIGHT-1", R, "eight/out/holm.json", {"forecast": "H1;H2;H3;H4;P1;P3;B1;B3;U1;U2", "change": "K1;K2;P2;C1;C2;D1;D2;B2;B4;S1;S2"}, "eight")
    holm("RECOVERY-1", R, "recovery/out/holm.json", {"forecast": "R1;R2;R5;R8", "change": "R3;R6a;R6b;R7"}, "recovery")
    holm("BOTTLENECK-1", R, "bottleneck/out/holm.json", {"forecast": "N1;N1r;N2;N3;N4;N4c;N4e;N4f;N4s;N4x;N5;N6;N7;N8;N9", "change": "N10;N10b"}, "bottleneck"); holm("BOTTLENECK-1", R, "bottleneck/out/holm_money.json", {"change": "M1;M3;M4", "stream": "M4c;M4e"}, "bottleneck")
    holm("THREE-1", R, "three/out/holm.json", {"forecast": "W1 chance of a big win;W2 Bitcoin and gold trades (worse of two);W3 predicted top end", "change": "W4 gold;W4 Bitcoin;W4 coins;W5 price-only model;S2 react every hour;Combined;C1 park in T-bills;C2 many coins", "stream": "O1;O2;O3;O4;O5;O6;O7;O8;E1 engine;S3 trade sudden moves"}, "three", "all_21")
    F = "confidence/out/"; C = "CONF-1"
    for f, spec in (("a_gdelt_btc", {"forecast": "tone|y5"}), ("a_gdelt_gold", {"forecast": "tone|y5"}), ("a_headlines", {"forecast": "A3 balance|y5;A4 fresh, agreed, not priced|y5;A5 stale|y5"}), ("a_text", {"forecast": "A6|y5"}), ("a_variance", {"forecast": "A7 GDELT news volume;A8 uncertainty words"}), ("b_btc", {"change": "B2 news on fixed size;B4 news on volatility sizing;B5 full model"}), ("b_gold", {"change": "B2 news on fixed size;B4 news on volatility sizing;B5 full model"}), ("b4_headlines", {"change": "B4 with headline balance"}), ("c2_releases", {"change": "bitcoin;gold"}), ("c3_split", {"change": "split by past risk"})):
        for kind, ks in spec.items():
            for k in ks.split(";"): v = at(load(R, F + f + ".json"), k); add(C, R, F + f + ".json", f + " " + k.replace("|", " "), v["p"], kind, gain=v.get("gain") if kind == "change" else None, se=v.get("se") if kind == "change" else None)
    for f in ("d1a_old_indexes", "d1b_other_funds", "d2_dips_other_coins", "d4_vix_roll", "d5_turn_of_month"): add(C, R, F + f + ".json", f, load(R, F + f + ".json")["p"], "stream")
    for f, k in (("real_news", "change"), ("real_combined", "change"), ("real_vol", "change")): add("CLONE-5", R, f"clones5/out/{f}.json", f, load(R, f"clones5/out/{f}.json")["p"], k, sib="clones5")
    add("CLONE-5", R, "clones5/out/real_dips.json", "D9", load(R, "clones5/out/real_dips.json")["D9"]["p"], "stream")
    holm("CLONES-V2", R, "clones_v2/out/holm.json", {"forecast": "E1;E10;E10b;E11;E12;E9;E9b;E3", "change": "E2;E4;E5", "stream": "E6;E7;E8;E8b;E13a;E13b;E14"}, "clones_v2")
    holm("INTEL-1", R, "intel1/out/holm.json", {"forecast": "C1;C2;C3;C6b;M1;M2;M3a;M3b", "stream": "C5;C6a;P1;P2;C4 shares, reverse thin own moves;C4 shares, follow busy own moves;C4 funds, reverse thin own moves;C4 funds, follow busy own moves", "change": "S"})
    holm("EDGE-1", R, "edge1/integ/out/holm.json", {"forecast": "F1;F2;F3;F4;W1;W2;W3;W4;W5;W6;T1;T2;T3;T4;T5;T6;inv1-futures-OI;inv1-miners;inv1-addresses;inv1-income;inv1-combined;inv1-GBTC", "stream": "F5;F6;F7", "change": "X1;X2;X3;X4;X5;X6"})
    E = load(T, "tech1/patterns/out/exam.json"); f = "tech1/patterns/out/"; n = [k for k, v in E.items() if isinstance(v, dict) and "p" in v and "day_average" in v]; [add("TECH-1", T, f + "exam.json", k, E[k]["p"], "forecast") for k in n]
    E = load(T, f + "lmw_exam.json"); [add("TECH-1", T, f + "lmw_exam.json", "shape " + k, v["p"], "forecast", "test of any change in spread: undirected") for k, v in E.items() if isinstance(v, dict) and "p" in v and "average" in v]
    pick("TECH-1", T, f + "context_exam.json", {"forecast": "B1 linear context;B2 trees;B3 against volatility and size of the breakout day;B5 big winners against big losers"}); pick("TECH-1", T, f + "picture_exam.json", {"forecast": "B4 picture beyond numbers;B6 all formations beyond trend facts"})
    E = load(T, f + "clones_exam.json"); [add("TECH-1", T, f + "clones_exam.json", "clone " + k, v["link"]["p"], "forecast") for k, v in E.items() if k in ("recognition", "fakeout", "quant", "combined") and isinstance(v, dict) and "link" in v]
    E = load(T, f + "money.json"); [add("TECH-1", T, f + "money.json", k, v["test"]["p"], "change", gain=v["test"]["gain"], se=v["test"]["se"]) for k, v in E.items() if isinstance(v, dict) and "test" in v and not re.search(r", (5|20) (sessions|days)", k)]
    E = load(T, "tech1/quant/out/exam.json")["tests"]; [add("TECH-1", T, "tech1/quant/out/exam.json", k, E[k]["p"], "change", "against a plain trend book on 98 markets", E[k]["gain"], E[k]["se"]) for k in ("q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8")]
    d = pd.DataFrame(ROWS); assert not d.duplicated(["study", "test"]).any(), d[d.duplicated(["study", "test"], keep=False)]
    d.loc[(d.study == "CLONES-V2") & (d.test == "E2"), "se"] = 25200 * 3.3855e-6      # stored as a daily figure
    return d


Z = lambda p, c=3.: np.clip(st.norm.isf(np.clip(p, 1e-6, 1 - 1e-6)), -c, c)
def storey(p, lam=.5): return min(1., float((p > lam).mean() / (1 - lam)))
def luck(sizes, rho, f, B=4000, seed=4, shift=0.):
    """f(p) under pure luck: tests of one study share correlation rho."""
    g = np.random.default_rng(seed); O = []
    for _ in range(B): z = np.concatenate([rho ** .5 * g.standard_normal() + (1 - rho) ** .5 * g.standard_normal(n) for n in sizes]) + shift; O.append(f(st.norm.sf(z)))
    return np.array(O)
def describe(d, name):
    p = d.p.values; z = Z(p); sizes = d.groupby("study").size().values; S = list(d.study.unique()); by = [z[(d.study == s).values] for s in S]; g = np.random.default_rng(9); bo = []
    for _ in range(5000): k = g.integers(0, len(S), len(S)); bo.append(np.concatenate([by[i] for i in k]).mean())
    fold = np.minimum(1, 2 * np.minimum(p, 1 - p)); q = [np.mean(b) for b in by]; r = dict(tests=len(d), studies=len(S), mean_z=float(z.mean()), mean_z_error_by_study=float(np.std(bo)), range90=[float(np.quantile(bo, a)) for a in (.05, .95)], mean_of_study_means=float(np.mean(q)), median_p=float(np.median(p)), spread_z=float(z.std()), below_05=float((p < .05).mean()), below_01=float((p < .01).mean()), above_95=float((p > .95).mean()), above_99=float((p > .99).mean()), share_null_low_side=storey(p), share_null_both_sides=storey(fold), histogram=[int(v) for v in np.histogram(p, np.linspace(0, 1, 11))[0]])
    # implied correlation inside studies: from the variance of study means under luck
    within = np.concatenate([b - b.mean() for b in by if len(b) > 1]); vw = float((within ** 2).sum() / max(1, sum(len(b) - 1 for b in by if len(b) > 1))); r["spread_inside_studies"] = vw ** .5
    ks = float(st.kstest(p, "uniform").statistic); r["distance_from_flat"] = ks; r["pure_luck"] = {}
    for rho in (0., .2, .5):
        s = luck(sizes, rho, lambda x: ((x < .05).mean(), (x > .95).mean(), Z(x).mean(), Z(x).std(), st.kstest(x, "uniform").statistic, storey(np.minimum(1, 2 * np.minimum(x, 1 - x)))), 1500); r["pure_luck"][rho] = dict(share_of_worlds_with_as_many_below_05=float((s[:, 0] >= r["below_05"]).mean()), as_many_above_95=float((s[:, 1] >= r["above_95"]).mean()), mean_z_this_low=float((s[:, 2] <= r["mean_z"]).mean()), mean_z_this_high=float((s[:, 2] >= r["mean_z"]).mean()), spread_this_wide=float((s[:, 3] >= r["spread_z"]).mean()), as_far_from_flat=float((s[:, 4] >= ks).mean()), mean_z_error=float(s[:, 2].std()), null_share_5_to_95=[float(np.quantile(s[:, 5], a)) for a in (.05, .95)])
    return r
def gains(d):
    """Average true gain of the money changes whose size and error were stored, points a year."""
    k = d[d.gain.notna() & (d.se > 0) & ~((d.study == "EIGHT-1") & (d.test == "D2"))].drop_duplicates(["study", "gain"]); w = 1 / (k.se ** 2 + 1.0 ** 2); S = list(k.study.unique()); g = np.random.default_rng(10); f = lambda x: float((x.gain / (x.se ** 2 + 1)).sum() / (1 / (x.se ** 2 + 1)).sum()); bo = [f(pd.concat([k[k.study == S[i]] for i in g.integers(0, len(S), len(S))])) for _ in range(1500)]
    # spread of true effects beyond noise (DerSimonian-Laird)
    v = k.se ** 2; w0 = 1 / v; m0 = (k.gain * w0).sum() / w0.sum(); Q_ = (w0 * (k.gain - m0) ** 2).sum(); tau2 = max(0., (Q_ - (len(k) - 1)) / (w0.sum() - (w0 ** 2).sum() / w0.sum()))
    return dict(tests=len(k), studies=len(S), median_error=float(k.se.median()), median_gain=float(k.gain.median()), share_positive=float((k.gain > 0).mean()), average_gain=f(k), range90=[float(np.quantile(bo, a)) for a in (.05, .95)], plain_average_trimmed=float(st.trim_mean(k.gain, .1)), spread_of_true_effects=float(tau2 ** .5), best=k.nlargest(5, "gain")[["study", "test", "gain", "se"]].values.tolist())


if __name__ == "__main__":
    import common as C
    d = collect(); d["z"] = Z(d.p.values); d.to_csv(f"{HERE}/out/pvalues.csv", index=False); print(d.groupby(["kind", "directed"]).size(), len(d)); u = d[d.directed]; money = u[u.kind.isin(["change", "stream"])]
    O = dict(total=len(d), by_kind={f"{a}, {'one-sided' if b else 'two-sided'}": int(n) for (a, b), n in d.groupby(["kind", "directed"]).size().items()}, studies=int(d.study.nunique()), forecast=describe(u[u.kind == "forecast"], "f"), change=describe(u[u.kind == "change"], "c"), stream=describe(u[u.kind == "stream"], "s"), all_money=describe(money, "m"), gains=gains(u[u.kind == "change"]))
    x = u[(u.kind == "forecast")]; vol = x.study.isin(["Magnitude", "V3 volatility", "V2 volatility"]) | x.test.isin(["H2", "R5", "R8", "E1", "D3", "A7 GDELT news volume", "H5 BTC", "H6 BTC", "H5 Gold", "H6 Gold"]) | x.test.str.contains("a_variance|M1 gold|M2 gold|M1 btc|M2 btc"); O["forecast_volatility"] = describe(x[vol], "v"); O["forecast_direction_and_trades"] = describe(x[~vol], "d"); un = d[~d.directed]; O["two_sided"] = dict(tests=len(un), below_05=float((un.p < .05).mean()), share_null=storey(un.p.values), histogram=[int(v) for v in np.histogram(un.p, np.linspace(0, 1, 11))[0]])
    O["holm_over_all_directed"] = {f"{r.study}: {r.test}": r.p for r in u[u.p < .05 / len(u)].itertuples() if r.kind != "other"}
    b = u[u.kind != "other"].sort_values("p"); m = len(b); k = np.flatnonzero(b.p.values <= .1 * np.arange(1, m + 1) / m); O["passes_10pct_false_discovery"] = {f"{r.study}: {r.test}": r.p for r in b.iloc[:(k.max() + 1 if len(k) else 0)].itertuples()}; O["by_study"] = {s: dict(n=len(v), mean_z=float(v.z.mean()), lowest=float(v.p.min())) for s, v in u[u.kind != "other"].groupby("study")}
    C.save(HERE, "pmap", O)
