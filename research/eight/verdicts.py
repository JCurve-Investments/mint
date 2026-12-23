"""Holm correction over every EIGHT-1 p-value."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)) + "/out/"; N = "P1 P2 P3 B1 B2 B3 B4 D1 D2 H1 H2 H3 H4 S1 S2 K1 K2 U1 U2 C1 C2".split(); q = sorted((json.load(open(f"{H}{n}.json"))["p"], n) for n in N); m = 0; R = {}
for i, (p, n) in enumerate(q): m = max(m, min(1, p * (len(q) - i))); R[n] = dict(p=float(f"{p:.3g}"), holm=round(m, 4))
json.dump(R, open(H + "holm.json", "w"), indent=1); print(len(q), R)
