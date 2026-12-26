from faults import *
def end(w):
    for k in ("ref", "mix"): w.program(k).V1_END = "2027-01-13"
W3 = {v: play(U, v, at(2027, 1, 24), end) for v in ("frozen", "theirs", "final")}; F = W3["frozen"]
for v in ("theirs", "final"): print("FWD-V1 ends 13 Jan", v, "REF identical", W3[v].rows("ref") == F.rows("ref"), "MIX identical", strip(W3[v], "mix") == strip(F, "mix"), last(W3[v], "ref"), last(W3[v], "mix"), set(show(W3[v], "mix", "CORE").values()))
K = {}
for v in W3:
    M = W3[v].program("mix"); r = []
    for d in (at(2027, 3, 16, 12), at(2027, 11, 9, 12), at(2028, 3, 14, 12)): Clock.t = d; k = M.Known([dict(kind="cb", key=str((d - 9 * DAY).date()) + "T00", sym="", value="1", extra="")]); M.START = (d - 9 * DAY).date(); M.from_coinbase(k, Clock.now()); r.append([(x["kind"], x["key"], x["sym"], x["value"], x["extra"]) for x in k.new])
    K[v] = r
print("clock changes March, November 2027, March 2028: prices identical", K["frozen"] == K["theirs"] == K["final"], [len(x) for x in K["final"]])
