"""Planted faults. Run: python3 -m unittest -v test_priceguard (standard library only)."""
import math, random, unittest
from priceguard import Guard
def path(n=200, seed=1, s=.02): r = random.Random(seed); p = [100.]; [p.append(p[-1] * math.exp(r.gauss(0, s))) for _ in range(n - 1)]; return p
def feeds(p, seed=2, gap=.0005): r = random.Random(seed); return [{k: x * (1 + r.gauss(0, gap)) for k in "ABC"} for x in p]
def feed(g, F): return [g.update(i, q) for i, q in enumerate(F)]
def ewsd(ser):
    v = None; L = .5 ** .05; x = [p for _, p in ser]
    for a, b in zip(x, x[1:]): r = (b / a - 1) ** 2; v = r if v is None else L * v + (1 - L) * r
    return math.sqrt(v)
class T(unittest.TestCase):
    def setUp(s): s.p = path(); s.F = feeds(s.p)
    def test_clean(s): g = Guard(); R = feed(g, s.F); s.assertTrue(all(r.ok and not r.alarms for r in R)); s.assertLess(max(abs(r.price / x - 1) for r, x in zip(R, s.p)), .003)
    def test_one_false_print(s):
        for f in (.1, .5, .9, 1.1, 2, 10):
            F = [dict(q) for q in s.F]; F[150]["A"] *= f; g = Guard(); R = feed(g, F); s.assertTrue(R[150].ok); s.assertLess(abs(R[150].price / s.p[150] - 1), .003); s.assertTrue(R[150].alarms); h = Guard(); feed(h, s.F); s.assertLess(abs(ewsd(g.series()) / ewsd(h.series()) - 1), .02)
    def test_one_frozen(s):
        F = [dict(q) for q in s.F]
        for i in range(150, 162): F[i]["B"] = F[149]["B"]
        g = Guard(); R = feed(g, F); s.assertTrue(all(r.ok for r in R)); s.assertTrue(all(any("unchanged" in a for a in R[i].alarms) for i in range(150, 162)))
    def test_two_frozen_stops(s):
        F = [dict(q) for q in s.F]; F[150]["A"], F[150]["B"] = F[149]["A"], F[149]["B"]; g = Guard(); R = feed(g, F); s.assertFalse(R[150].ok); s.assertEqual(R[150].price, R[149].price); s.assertTrue(R[151].ok)
    def test_all_disagree_stops(s): F = [dict(q) for q in s.F]; F[150]["A"] *= .9; F[150]["B"] *= 1.1; g = Guard(); s.assertFalse(feed(g, F)[150].ok)
    def test_two_wrong_alike_stops(s):
        """two sources wrong by the same large amount outvote the third: the split plus the jump stops trading"""
        F = [dict(q) for q in s.F]; F[150]["A"] *= .8; F[150]["B"] *= .8; g = Guard(); R = feed(g, F); s.assertFalse(R[150].ok); s.assertTrue(R[151].ok); s.assertTrue(R[150].alarms)
    def test_two_wrong_alike_small_passes_and_is_healed(s):
        """known hole: the same small error in two sources passes, with an alarm; the repair heals the memory"""
        p = [100.] * 100; p = [x * (1 + .001 * (i % 3)) for i, x in enumerate(p)]; C = feeds(p); F = [dict(q) for q in C]; F[50]["A"] *= .97; F[50]["B"] *= .97; g = Guard(); R = feed(g, F); s.assertTrue(R[50].ok and R[50].alarms); ch = g.repair({i: C[i] for i in range(40, 100)}); s.assertEqual([c[0] for c in ch], [50]); h = Guard(); feed(h, C); s.assertAlmostEqual(ewsd(g.series()), ewsd(h.series()), 12)
    def test_late_clock_two_sources_known_hole(s):
        """two sources one slot late agree with each other: only the caller's time-stamp check stops this"""
        F = [dict(q) for q in s.F]
        for i in range(150, 170): F[i]["A"], F[i]["B"] = s.F[i - 1]["A"], s.F[i - 1]["B"]
        s.assertTrue(any(r.alarms for r in feed(Guard(), F)[150:170]))
    def test_missing(s):
        F = [dict(q) for q in s.F]; F[150]["A"] = None; F[151] = dict(A=None, B=None, C=F[151]["C"])
        for i in range(160, 166): F[i] = dict(A=None, B=None, C=None)
        g = Guard(); R = feed(g, F); s.assertTrue(R[150].ok); s.assertFalse(R[151].ok); s.assertFalse(R[162].ok); s.assertTrue(any("person" in a for a in R[163].alarms)); s.assertTrue(R[166].ok); s.assertEqual(len(g.series()), 193); g.repair({i: s.F[i] for i in range(140, 180)}); s.assertEqual(len(g.series()), 200)
    def test_nonsense(s):
        for x in (0, -5., float("nan"), float("inf"), "12"): g = Guard(); F = [dict(q) for q in s.F]; F[150]["A"] = x; s.assertTrue(feed(g, F)[150].ok)
    def test_real_crash_passes(s): F = [{k: v * (.6 if i >= 150 else 1) for k, v in q.items()} for i, q in enumerate(s.F)]; g = Guard(); s.assertTrue(all(r.ok and not r.alarms for r in feed(g, F)))
    def test_gold_units(s):
        U = dict(A=1., B=.093, C=1.004); F = [{k: v * U[k] for k, v in q.items()} for q in s.F]; g = Guard("move"); R = feed(g, F); s.assertTrue(all(r.ok for r in R)); s.assertLess(abs(R[-1].price / R[0].price / (s.p[-1] / s.p[0]) - 1), .02)
        F[150]["A"] *= 1.1; g = Guard("move"); R = feed(g, F); s.assertTrue(R[150].ok and R[151].ok); s.assertLess(abs(R[160].price / R[0].price / (s.p[160] / s.p[0]) - 1), .02)
    def test_no_future(s): g = Guard(); a = [r.price for r in feed(g, s.F[:150])]; F = s.F[:150] + [{k: v * 3 for k, v in q.items()} for q in s.F[150:]]; h = Guard(); s.assertEqual(a, [r.price for r in feed(h, F)[:150]])
if __name__ == "__main__": unittest.main()
