"""Verifier: verify must refuse a changed row, input or rules file"""
import sys; sys.path.insert(0, "/home/user/mint/research/engineer/review/verify")
from holes import *
market(2); up = World(name="up"); up.faults = [quietfaults(2)]; up.go(at(2026, 12, 23, 12), at(2027, 1, 12), refs=False, mixs=False); e = at(2027, 1, 11, 12)
w = play(up, "t", lambda k, i, x: x, e, ("mix", "ref")); print("clean", w.run("ref", e, "verify"), w.run("mix", e, "verify"))
for k, fs in (("ref", (f"{REF}/log/daily.csv", f"{REF}/log/inputs.jsonl", f"{REF}/RULES.md")), ("mix", (f"{MIX}/log/daily.csv", f"{MIX}/log/inputs.csv", f"{MIX}/RULES.md"))):
    for f in fs:
        p = f"{w.dir}/{f}"; s = open(p, newline="").read(); i = next(j for j in range(len(s) // 2, len(s)) if s[j] in "12345678"); open(p, "w", newline="").write(s[:i] + str(int(s[i]) + 1) + s[i + 1:]); print(k, f.split("/")[-1], w.run(k, e, "verify"), "| run:", w.run(k, e)[0]); open(p, "w", newline="").write(s)
