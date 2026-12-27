"""Planted faults for alarm.py; no network. python3 -B test_alarm.py"""
import os, sys, tempfile, unittest
from datetime import datetime, timedelta, timezone
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alarm as A

NOW = datetime(2027, 1, 13, 12, 31, tzinfo=timezone.utc)
SLOTS = [(datetime(2027, 1, 11, tzinfo=timezone.utc) + timedelta(hours=6 * k)) for k in range(11)]
DAYS = ["2027-01-08", "2027-01-11", "2027-01-12"]
key = lambda t: t.strftime("%Y-%m-%dT%H:%M")  # noqa: E731
T1 = "Best MINT's paper test"


class World(unittest.TestCase):
    def setUp(s):
        s.d = tempfile.TemporaryDirectory()
        s.addCleanup(s.d.cleanup)
        A.LOG = s.d.name + "/log/checks.csv"
        s.b = {key(t): 50000. + 100 * k for k, t in enumerate(SLOTS)}
        s.g = dict(zip(DAYS, (3600., 3650., 3640.)))
        btc = {int(t.timestamp()): s.b[key(t)] for t in SLOTS}
        tok = {A.gold_mark(d): v * .99 for d, v in s.g.items()} | {int(t.timestamp()): 3600. for t in SLOTS}
        s.S = {n: dict(btc) for n in ("Kraken", "Deribit", "Hyperliquid")} | {n: dict(tok) for n in (*A.PAXG, "XAUT", "gold contract")} | {"gold fund": {d: v / 11 for d, v in s.g.items()}}
        s.bad = []
        A.ask = lambda _: s.S
        A.used = lambda since, now: ([(k, "bitcoin", T1, v, None) for k, v in s.b.items()] + [(d, "gold", T1, s.g[d], (c, s.g[c])) for c, d in zip(DAYS, DAYS[1:])]
                                + [(k, "gold", A.LIVE, 3600., None) for k in s.b], s.bad)

    def go(s, now=NOW):
        old = A.read_rows()
        new, _ = A.work({(r["moment"], r["asset"], r["used_by"]) for r in old}, now)
        if new:
            os.makedirs(os.path.dirname(A.LOG), exist_ok=True)
            with open(A.LOG, "a", newline="") as f:
                w = A.csv.DictWriter(f, A.COLUMNS, lineterminator="\n")
                if not old:
                    w.writeheader()
                w.writerows(new)
        return new, A.tell(old, new)

    def test_clean(s):
        new, say = s.go()
        s.assertEqual((len(new), say), (24, []))
        s.assertEqual(s.go(), ([], []))                                       # nothing twice

    def test_wrong_bitcoin_said_once_and_over(s):
        for k in list(s.b)[4:6]:
            s.b[k] *= .9
        _, say = s.go()
        s.assertEqual([x.split(":")[0] for x in say], ["WARNING", "OVER"])

    def test_wrong_gold(s):
        s.g["2027-01-12"] *= 1.05
        _, say = s.go()
        s.assertEqual(len(say), 1)
        s.assertIn("gold close of 2027-01-12", say[0])

    def test_true_crash_is_silent(s):
        for k in list(s.b)[5:]:
            s.b[k] *= .6
            for n in ("Kraken", "Deribit", "Hyperliquid"):
                s.S[n][int(datetime.fromisoformat(k + "+00:00").timestamp())] *= .6
        s.assertEqual(s.go()[1], [])

    def test_one_other_source_wrong_is_silent(s):
        s.S["Kraken"] = {k: v * 1.3 for k, v in s.S["Kraken"].items()}
        s.assertEqual(s.go()[1], [])

    def test_all_differ(s):
        s.S["Kraken"] = {k: v * 1.3 for k, v in s.S["Kraken"].items()}
        s.S["Deribit"] = {k: v * 1.1 for k, v in s.S["Deribit"].items()}
        s.assertEqual([x.split(":")[0] for x in s.go()[1]], ["UNCLEAR"])

    def test_silent_sources_wait_then_say(s):
        for n in ("Deribit", "Hyperliquid"):
            s.S[n] = {}
        new, say = s.go()
        s.assertEqual([r["result"] for r in new if r["asset"] == "bitcoin" and r["result"] != "ok"], ["NOT CHECKED"] * 3)     # only those over two days old
        s.assertEqual(len(say), 1)

    def test_used_price_no_number(s):
        k = list(s.b)
        s.b[k[0]], s.b[k[2]], s.b[k[4]], s.b[k[6]] = None, 0, "x", float("nan")
        new, say = s.go()
        s.assertEqual(sum(r["result"] == "WRONG" for r in new), 4)
        s.assertEqual(sum(x.startswith("WARNING") for x in say), 4)

    def test_token_leaves_gold(s):
        for n in A.PAXG:
            s.S[n] = {k: v * (.9 if k > A.gold_mark(DAYS[1]) else 1) for k, v in s.S[n].items()}
        _, say = s.go()
        s.assertEqual(say, [])                                                # the future and a right live price stay right

    def test_live_token_wrong_is_heard(s):
        for n in A.PAXG:
            s.S[n] = {k: v * .9 for k, v in s.S[n].items()}
        u = A.used
        A.used = lambda a, b: ([x[:3] + (3240.,) + x[4:] if x[2] == A.LIVE else x for x in u(a, b)[0]], [])
        self_say = s.go()[1]
        s.assertTrue(any(x.startswith("WARNING") and A.LIVE in x for x in self_say))

    def test_odd_rows_do_not_silence_others(s):
        s.b[list(s.b)[3]] *= .5
        u = A.used
        A.used = lambda a, b: ([("2027-01-12T05", "gold", T1, 1., ("x", None)), ("2027-01-13", "gold", T1, 3600., ("2027-01-12", None)), ("2027-01-10T00:00", "bitcoin", A.LIVE, "none saved", None)] + u(a, b)[0], [])
        new, say = s.go()
        s.assertTrue(any(x.startswith("WARNING") for x in say))
        s.assertTrue(any(x.startswith("MISSING") for x in say))
        s.assertTrue(any(r["result"] == "UNREADABLE" for r in new))

    def test_over_after_a_gap_and_cut_line(s):
        row = lambda m, x: dict(moment=m, asset="bitcoin", used_by=T1, used=1, others_say="", gap_percent="", others="", result=x)  # noqa: E731
        s.assertEqual([x[:4] for x in A.tell([row("1", "WRONG"), row("2", "NOT CHECKED")], [row("3", "ok")])], ["OVER"])
        s.go()
        with open(A.LOG) as f:
            t = f.read()
        with open(A.LOG, "w") as f:
            f.write(t[:-20])
        A.main(True)
        s.assertEqual(len(A.read_rows()), 24)

    def test_stopped(s):
        import contextlib, io
        A.used = lambda since, now: ([], ["x: OSError"])
        f = io.StringIO()
        with contextlib.redirect_stdout(f):
            A.main(True, A.datetime(2026, 12, 29, 12, 31, tzinfo=timezone.utc))
            A.main(True, A.datetime(2026, 12, 30, 12, 31, tzinfo=timezone.utc))
        s.assertEqual(f.getvalue().count("STOPPED"), 3)                       # Bitcoin of three users, once
        s.assertIn("can't read x", f.getvalue())


if __name__ == "__main__":
    unittest.main()
