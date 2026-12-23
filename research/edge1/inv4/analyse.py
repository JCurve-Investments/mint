"""usage: analyse.py run | choose | exam | near.   run = simulate every fetched day (no summary printed); choose reads the first half only."""
from sim import *
from scipy import stats as st
CUT = "2023-10-22"; RAW = "/tmp/e8/raw/e1/inv4/cases.parquet"; YR = 21.4 * .5 / 100; MAIN = (.1, "deribit")
R = json.load(open("out/random_starts.json")); OWN = dict(json.load(open("out/book_trades.json")))
def save(n, o): json.dump(o, open(f"out/{n}.json", "w"), indent=1, default=lambda v: round(float(v), 4))
def run():
    d = pd.read_parquet(RAW) if os.path.exists(RAW) else None; have = set(d.day) if d is not None else set(); O = [] if d is None else [d]
    for D in sorted({f[:10] for f in os.listdir(TK) if f.endswith(".t.parquet")} - have): O.append(pd.DataFrame(one(D, R, OWN)))
    d = pd.concat(O); d.to_parquet(RAW); print("days", d.day.nunique(), "holes", d[d.name == "hole"].groupby("smp").size().to_dict())
def table(d, size, venue):
    """adds saving against the immediate order of the same case, with fee and price parts"""
    mk, tk = FEE[venue]; x = d[d["size"] == size].copy(); x["cost"] = x.px + mk * x.f + tk * (1 - x.f); b = x[x.name == "1 immediate"].set_index(["smp", "t0", "g"]).cost; x["base"] = b.reindex(pd.MultiIndex.from_frame(x[["smp", "t0", "g"]])).values; x["save"] = x.base - x.cost; x["fee"] = (tk - mk) * x.f; x["price"] = x["save"] - x.fee; return x
def clus(x, c): v = x.groupby("day")[c].mean(); return float(v.mean()), float(v.std() / len(v) ** .5), len(v)
def worst(c): c = np.sort(c)[::-1]; return float(c[:max(1, len(c) // 20)].mean())
def line(x): m, s, n = clus(x, "save"); a = x[x["after"].notna()]; return dict(cases=len(x), days=n, filled=x.f.mean(), saving=m, se=s, fee_part=clus(x, "fee")[0], price_part=clus(x, "price")[0], price_se=clus(x, "price")[1], cost=clus(x, "cost")[0], worst5=worst(x.cost.values), after_fill=a["after"].mean() if len(a) else None, wait=x.wait.mean(), points_a_year=m * YR)
def pair(x, a, b):
    """saving of a over b, day averages, one-sided p"""
    q = lambda n: x[x.name == n].set_index(["day", "t0", "g"])["save"]; v = (q(a) - q(b)).groupby("day").mean().dropna(); h = len(v) // 2; return dict(mean=v.mean(), se=v.std() / len(v) ** .5, days=len(v), p=float(st.ttest_1samp(v, 0, alternative="greater").pvalue), halves=[v.iloc[:h].mean(), v.iloc[h:].mean()])
def holm(P): k = sorted(P, key=P.get); o = {}; m = 0.; [o.__setitem__(n, m := max(m, min(1., (len(k) - i) * P[n]))) for i, n in enumerate(k)]; return o
def choose():
    d = pd.read_parquet(RAW); d = d[d.day <= CUT]; x = table(d, *MAIN); O = {n: dict(H=line(x[(x.name == n) & (x.smp == "H")]), R=line(x[(x.name == n) & (x.smp == "R")])) for n in SET}; sc = {n: (v["H"]["saving"] + v["R"]["saving"]) / 2 for n, v in O.items()}; C = {f: max((n for n in SET if n[0] == f), key=sc.get) for f in "3456"}; C["finalist"] = max(C.values(), key=sc.get)
    save("practice", dict(table=O, score=sc, chosen=C)); json.dump(C, open("out/choice.json", "w"), indent=1); print(C)
    for n in SET: print(f"{n:42s} score {sc[n]:6.2f} | H save {O[n]['H']['saving']:6.2f} ({O[n]['H']['se']:.2f}) fill {O[n]['H']['filled']:.2f} price {O[n]['H']['price_part']:6.2f} worst {O[n]['H']['worst5']:6.1f} | R save {O[n]['R']['saving']:6.2f} ({O[n]['R']['se']:.2f}) fill {O[n]['R']['filled']:.2f} price {O[n]['R']['price_part']:6.2f}")
def exam():
    C = json.load(open("out/choice.json")); d = pd.read_parquet(RAW); e = d[d.day > CUT]; x = table(e, *MAIN); P2 = "2 patient 30m"; H, Rr = x[x.smp == "H"], x[x.smp == "R"]; E = {"E1 simple patient against immediate": (P2, "1 immediate")}
    for i, f in enumerate("3456"): E[f"E{i + 2} {C[f]} against simple patient"] = (C[f], P2)
    E[f"E6 {C['finalist']} against immediate"] = (C["finalist"], "1 immediate"); T = {k: dict(H=pair(H, *v), R=pair(Rr, *v)) for k, v in E.items()}; hp = holm({k: v["H"]["p"] for k, v in T.items()}); [T[k].update(holm=hp[k]) for k in T]
    names = ["1 immediate", "2 patient 5m", "2 patient 15m", P2, "2 patient 60m"] + [C[f] for f in "3456"]; O = dict(chosen=C, tests=T, H_exam={n: line(H[H.name == n]) for n in names}, R_exam={n: line(Rr[Rr.name == n]) for n in names}, all_settings_exam={n: dict(H=clus(H[H.name == n], "save")[:2], R=clus(Rr[Rr.name == n], "save")[:2]) for n in SET})
    y = table(d, *MAIN); O["whole_sample"] = {s: {n: line(y[(y.smp == s) & (y.name == n)]) for n in names} for s in "HRB"}
    O["sizes_and_venues_whole_H"] = {f"{v}, {z} BTC": {n: line((q := table(d, z, v))[(q.smp == "H") & (q.name == n)]) for n in ("1 immediate", P2, C["finalist"])} for v in FEE for z in (.02, .1, 1.)}
    h = y[(y.name == P2) & (y.smp == "H")]; O["patient_by_hour_H"] = {int(k): dict(n=len(g), saving=g["save"].mean(), se=g["save"].std() / len(g) ** .5, filled=g.f.mean()) for k, g in h.groupby((h.t0 // 3.6e6 % 24).astype(int))}
    u = h[h.f < 1]; O["patient_unfilled_H"] = dict(share=len(u) / len(h), saving_when_filled=h[h.f == 1]["save"].mean(), saving_when_not=u["save"].mean()); O["half_gap_hp"] = h.gap.describe().to_dict(); O["queue_btc"] = h.queue.describe().to_dict()
    save("exam", O); print(json.dumps({k: O[k] for k in ("tests", "patient_by_hour_H", "patient_unfilled_H", "half_gap_hp", "queue_btc")}, indent=0, default=lambda v: round(float(v), 4)))
    for s, T_ in (("H exam", O["H_exam"]), ("R exam", O["R_exam"]), ("B all", O["whole_sample"]["B"])):
        for n, v in T_.items(): print(s, n, {k: round(z, 3) if z is not None else None for k, z in v.items()})
    for k, v in O["sizes_and_venues_whole_H"].items(): print(k, {n: (round(z["saving"], 2), round(z["se"], 2), round(z["cost"], 2), round(z["filled"], 3)) for n, z in v.items()})
if __name__ == "__main__": globals()[sys.argv[1]]()
