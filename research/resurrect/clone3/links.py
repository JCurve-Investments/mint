"""Description only: link of each real clue with next week's result, 21 markets, 2013 on, errors by week. Also marks the no-bet tests in real.json."""
from real import *
if __name__ == "__main__":
    d = panel(OLD); n = panel(d3.NEW); o = {}
    for nm, q in (("21 markets", d), ("22 new markets", n)):
        k = np.asarray(q["weeks"] >= "2013"); k[-1] = False
        for j, c in enumerate(q["clues"]):
            x, y, L = q["X"][j][:, k], q["y"][:, k], q["live"][:, k] & (q["X"][j][:, k] != 0)
            if L.sum() < 100: continue
            y = np.where(L, np.nan_to_num(y), 0.); sx, sy = x[L].std(), y[L].std(); m = x[L].mean(); my = y[L].mean(); p = (np.where(L, (x - m) * (y - my), 0.)).sum(0) / (sx * sy * L.sum()); w = p.reshape(-1)[:len(p) // 13 * 13].reshape(-1, 13).sum(1); o[f"{nm} {c}"] = dict(link=float(p.sum()), se=float(w.std() * len(w) ** .5), n=int(L.sum()))
    R = json.load(open(f"{HERE}/out/real.json"))
    for t in R["tests"]:
        if t["bet_size"] < .01: t["power"] = "not meaningful: the clone never bet (power of the clone itself: out/plant.json)"; t["years_for_1pt"] = None
    json.dump(R, open(f"{HERE}/out/real.json", "w"), indent=1); CM.save(HERE, "links", o)
    a = pd.read_csv(f"{HERE}/out/realism.csv")
    for g in GENS: print(g, a[f"{g}_early_ok"].sum(), a[f"{g}_late_ok"].sum(), len(a), "never right:", (a.market + " " + a.what)[~a[f"{g}_early_ok"] & ~a[f"{g}_late_ok"]].tolist())
