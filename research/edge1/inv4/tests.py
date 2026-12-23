"""Hand-made books with known answers."""
from sim import *
n = 20000; q = pd.DataFrame(dict(t=np.arange(n) * 100., b=1000000, a=1000001, bq=5., aq=3.)); T = lambda L: pd.DataFrame(L, columns=["t", "p", "q", "sell"]).astype(dict(t="f8", p="i4", q="f4", sell=bool)); far = (1.9e6, 1000001, 1., False)
s = Side(q, T([(1.5e3, 1000000, 9., True), far]), 1); assert s.rest(1000., 5, .1)[1] == 0                      # trade before arrival does not count (arrives at 2.0 s)
s = Side(q, T([(3e3, 1000000, 5., True), far]), 1); assert s.rest(1000., 5, .1)[1] == 0                       # only the queue ahead was served
s = Side(q, T([(3e3, 1000000, 5.05, True), far]), 1); r = s.rest(1000., 5, .1); assert abs(r[1] - .5) < 1e-4 and abs(r[0] - 1000000.5) < 1e-3, r     # half resting, half immediate
s = Side(q, T([(3e3, 1000000, 6, True), far]), 1); r = s.rest(1000., 5, .1); assert r[1] == 1 and r[0] == 1000000 and r[2] == 3e3
s = Side(q, T([(3e3, 999999, .01, True), far]), 1); assert s.rest(1000., 5, .1)[1] == 1                        # traded through
s = Side(q, T([(3e3, 1000001, 60, False), far]), 1); assert s.rest(1000., 5, .1)[1] == 0; s = Side(q, T([(3e3, 1000001, 60, False), far]), -1); r = s.rest(1000., 5, .1); assert r[1] == 1 and r[0] == -1000001      # the sell side gets it
assert s.now(1000., .1)[0] == -1000000 and Side(q, T([far]), 1).now(1000., 4.)[0] > 1000001
q2 = q.copy(); q2.loc[100:, ["b", "a"]] += 300; s = Side(q2, T([(6e4, 1000300, 6, True), far]), 1)               # price jumps 3 hp away at 10 s
assert s.rest(1000., 5, .1)[1] == 0; r = s.rest(1000., 5, .1, 2, 5); assert r[1] == 1 and r[0] == 1000300, r; r = s.rest(1000., 5, .1, 2, 5, 2.5); assert r[1] == 0 and r[3] == 11000 and r[0] == 1000301, r
s = Side(q2, T([(5e3, 1000000, 5.05, True), (6e4, 1000300, 5.04, True), far]), 1); r = s.rest(1000., 5, .1, 2, 5); assert abs(r[1] - .9) < 1e-3, r     # .05 at the old price, .04 at the new, .01 bought at the end
print("all tests pass")
