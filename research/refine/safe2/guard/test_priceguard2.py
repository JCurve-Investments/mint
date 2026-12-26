"""Version 1's 13 tests, unchanged, run on version 2, then new ones. Run: python3 -m unittest test_priceguard2 (standard library only)."""
import importlib, os, sys, tempfile, unittest; sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H]
import priceguard2; from priceguard2 import Guard
sys.modules["priceguard"] = priceguard2; sys.path.append(os.path.join(H, "../../safe/guard")); old = importlib.import_module("test_priceguard"); assert old.Guard is Guard
path, feeds, feed = old.path, old.feeds, old.feed
class Old13(old.T):
    """test_one_frozen FAILS on purpose of rule 5: a true +5.4% move falls into the time one source is frozen, and version 2 waits for a third or for four slots. Left failing; see REPORT.md."""
class New(unittest.TestCase):
    def setUp(s): s.p = path(); s.C = feeds(s.p); s.F = [dict(q) for q in s.C]
    def wrong(s, R, a, b): return sum(r.ok and abs(r.price / s.p[i] - 1) > .02 for i, r in enumerate(R[a:b], a))
    def test_two_wrong_alike_never_believed(s):
        for i in range(150, 200): s.F[i]["A"] *= .8; s.F[i]["B"] *= .8
        R = feed(Guard(), s.F); s.assertFalse(any(r.ok for r in R[150:])); s.assertTrue(all(r.alarms for r in R[150:]))
    def test_released_by_the_third_or_a_person(s):
        for i in range(150, 160): s.F[i]["A"] *= .8; s.F[i]["B"] *= .8
        R = feed(Guard(), s.F); s.assertFalse(R[159].ok); s.assertTrue(all(r.ok for r in R[160:]))
        g = Guard(); feed(g, s.F[:153]); r = g.confirm(152, ["C"], "AP"); s.assertTrue(r.ok); s.assertLess(abs(r.price / s.p[152] - 1), .003)
    def test_wrong_pair_at_different_times(s):
        for i in range(140, 200): s.F[i]["A"] *= .9
        for i in range(150, 200): s.F[i]["B"] *= .9
        s.assertEqual(s.wrong(feed(Guard(), s.F), 0, 200), 0)
    def test_third_silent(s):
        for i in range(150, 160): s.F[i] = dict(A=s.F[i]["A"] * .8, B=s.F[i]["B"] * .8, C=None)
        R = feed(Guard(), s.F); s.assertFalse(any(r.ok for r in R[150:154])); s.assertTrue(R[154].ok)                # known limit: believed after four slots if nobody acts
        for i in range(155, 170): s.F[i] = dict(A=s.C[i]["A"] * .8, B=s.C[i]["B"] * .8, C=s.C[i]["C"])
        R = feed(Guard(), s.F); s.assertFalse(any(r.ok for r in R[155:170])); s.assertTrue(R[170].ok)                # but not once the third contradicts
    def test_asked_again(s): g = Guard(); feed(g, s.F[:150]); q = dict(s.F[150]); q["A"] *= .8; q["B"] *= .8; s.assertFalse(any(g.update(150, q).ok for _ in range(20))); s.assertTrue(g.update(150, s.F[150]).ok); s.assertTrue(g.update(150, q).ok); s.assertLess(abs(g.series()[-1][1] / s.p[150] - 1), .003)
    def test_restart(s):
        g = Guard(); q = dict(s.F[150]); q["A"] *= .8; q["B"] *= .8; s.assertFalse(g.update(150, q).ok); a = Guard(); feed(a, s.F[:150]); a.update(150, q); b = Guard().loads(a.dumps()); s.assertFalse(b.update(151, q).ok); s.assertTrue(b.update(152, s.F[152]).ok); s.assertEqual(a.series(), b.series()[:len(a.series())])
    def test_stamps(s):
        g = Guard(stamped=True, age=600); T = lambda i, late=0: {k: (v, i * 21600 - late) for k, v in s.F[i].items()}
        for i in range(100): s.assertTrue(g.update(i * 21600, T(i)).ok)
        q = T(100); q["A"] = (q["A"][0], 99 * 21600); q["B"] = (q["B"][0], None); r = g.update(100 * 21600, q); s.assertFalse(r.ok); s.assertTrue(any("time stamp" in a for a in r.alarms)); s.assertTrue(g.update(101 * 21600, T(101, 500)).ok)
        q = T(102); q = {k: (v[0], v[1] + 3600) for k, v in q.items()}; s.assertFalse(g.update(102 * 21600, q).ok)
    def test_gold_handover(s):
        for i in range(148, 151): s.F[i]["A"] = None
        for i in range(151, 200): s.F[i]["B"] = None
        R = feed(Guard("move"), s.F); s.assertTrue(all(r.ok or any("no third source" in a for a in r.alarms) for r in R)); s.assertLess(sum(not r.ok for r in R), 5); s.assertLess(abs(R[-1].price / R[0].price / (s.p[-1] / s.p[0]) - 1), .02)
    def test_true_crash_slow_source(s):
        for i in range(150, 200): s.F[i] = {k: v * .8 for k, v in s.F[i].items()}
        for i in range(150, 154): s.F[i]["C"] = s.C[149]["C"] * (1 - .02 * (i - 149))
        R = feed(Guard(), s.F); s.assertFalse(any(r.ok for r in R[150:154])); s.assertTrue(all(r.ok for r in R[154:]))
    def test_passive(s):
        out = []; g = Guard(passive=True, write=out.append); s.assertTrue(all(g.update(i, q) is None for i, q in enumerate(s.F[:50]))); s.assertEqual(out, []); g.update(50, dict(A=None, B="x", C=1.)); s.assertEqual(len(out), 1); g.update("text", 7); g.update(51, None); s.assertEqual(len(out), 3); Guard(passive=True, write=lambda x: 1 / 0).update(1, None)
    def test_watch(s):
        import json, watch
        with tempfile.TemporaryDirectory() as d:
            a, m = d + "/a.txt", d + "/m.json"; L = [json.dumps(dict(slot=i * 21600, kind="level", answers={k: [v * (.8 if i >= 25 and k != "C" else 1), i * 21600] for k, v in s.F[i].items()})) for i in range(30)]
            watch.main(a, m, L[:26]); watch.main(a, m, L[26:] + ["{"]); s.assertEqual(len(open(a).read().splitlines()), 6)
if __name__ == "__main__": unittest.main()
