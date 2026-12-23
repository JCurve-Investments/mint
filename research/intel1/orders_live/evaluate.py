"""FWD-ORDERS verdict. usage: evaluate.py status | verdict. `verdict` refuses to run before 120 finished runs, or before 23 Mar 2027 if there are fewer. Rules: PREREG_ORDERS.md."""
import csv, datetime as dt, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); RE = f"{H}/log/results.csv"; FIRST = "2026-12-24"
def runs(v):
    G = {}
    for r in csv.DictReader(open(RE)) if os.path.exists(RE) else []:
        t = dt.datetime.strptime(r["run"], "%Y-%m-%dT%H:%M")
        if r["venue"] == v and r["run"] >= FIRST and t.hour in ((0, 12) if t.day % 2 else (6, 18)): G.setdefault(r["run"], []).append(r)   # only runs at the planned hours count
    first = {}
    for k in sorted(G): first.setdefault(k[:13], k)                               # one run an hour at most
    return {k: G[k] for k in first.values() if any(r["with_move"] == "1" for r in G[k])}
def main(what):
    D = runs("deribit"); n = len(D); print("finished runs", n)
    if what == "status": return
    if n < 120 and dt.date.today() < dt.date(2027, 3, 23): print("too early for a verdict"); return
    D = {k: [r for r in L if r["with_move"] == "1"] for k, L in D.items()}; x = [sum(float(r["saving"]) for r in L) / len(L) for L in D.values()][:120]; n = len(x); m = sum(x) / n; se = (sum((v - m) ** 2 for v in x) / (n - 1) / n) ** .5; p = .5 * math.erfc(m / se / 2 ** .5); a, b = sum(x[:n // 2]) / (n // 2), sum(x[n // 2:]) / (n - n // 2)
    print(f"average saving {m:.2f} hundredths of a percent, error {se:.2f}, p {p:.4f}, halves {a:.2f} {b:.2f}:", "PASS" if m >= 1 and p < .05 and min(a, b) > 0 else "FAIL")
    for v, w in (("deribit", "1"), ("deribit", "0"), ("kraken", "1"), ("kraken", "0")): R = [r for L in runs(v).values() for r in L if r["with_move"] == w]; f = [r for r in R if r["filled"] == "1"]; k = [float(r["move_5m_after_fill"]) for r in f if r["move_5m_after_fill"]]; print("shown only:", v, "with the day's move" if w == "1" else "against it", "filled", round(len(f) / max(len(R), 1), 3), "saving", round(sum(float(r["saving"]) for r in R) / max(len(R), 1), 2), "price move 5 minutes after a fill", round(sum(k) / max(len(k), 1), 2))
if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 1 else "status")
