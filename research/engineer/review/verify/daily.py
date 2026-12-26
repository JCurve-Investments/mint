"""Verifier: daily check with damaged files, own small repository stand-in (git faked), for old and repaired program"""
import importlib.util, json, sys
def load(p):
    s = importlib.util.spec_from_file_location("c", p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
import datetime as dt
now = dt.datetime(2027, 1, 20, 13, 20, tzinfo=dt.timezone.utc); days = [(now.date() - dt.timedelta(i)).isoformat() for i in range(1, 9)][::-1]
px = {f"{d}T{h}": 60000. + i for i, d in enumerate(days) for h in ("00", "06", "12", "18")}; gold = {d: 4000. for d in days}
D = "day,hash\n" + "".join(f"{d},x\n" for d in days); R = "decision_utc,hash\n" + "".join(f"{d}T{h}:00:00Z,x\n" for d in days + [now.date().isoformat()] for h in ("00", "06", "12", "18"))
for name, p in (("old", "/tmp/eng_verify/fw/sac4s0/research/forward_checks/daily_check.py"), ("new", "/tmp/eng_verify/rep/sac4s0/research/forward_checks/daily_check.py")):
    m = load(p); m.git = lambda *a, **k: now.isoformat() if a[0] == "log" else ""
    def go(**ch):
        def show(b, f):
            if b != "1hg7pr" and b != "5ehhq1": return ""
            k = "daily" if f.endswith("daily.csv") else "dec" if f.endswith("decisions.csv") else "btc" if "btc_6h" in f else "gold"
            return ch.get(k, dict(daily=D, dec=R, btc=json.dumps(px), gold=json.dumps(gold))[k])
        m.show = show
        try: return [x for x in m.checks(now) if x[0].startswith(("FWD-V1",)) and x[1]]
        except Exception as e: return f"CHECK BREAKS OFF {type(e).__name__}: {e}"
    k = f"{days[-1]}T06"
    for n, c in {"clean": {}, "prices empty": dict(btc=""), "prices half": dict(btc=json.dumps(px)[:-9]), "prices a list": dict(btc="[1,2]"), "a list inside": dict(btc=json.dumps({**px, k: [1]})), "null inside": dict(btc=json.dumps({**px, k: None})), "zero": dict(btc=json.dumps({**px, k: 0})), "NaN": dict(btc=json.dumps({**px, k: float("nan")})), "x1.3": dict(btc=json.dumps({**px, k: 78000})),
                 "one price": dict(btc="{}"), "gold +12%": dict(gold=json.dumps({**gold, days[-1]: 4480.})), "daily missing": dict(daily=""), "daily last line cut": dict(daily=D[:-8]), "daily header damaged": dict(daily="xx" + D), "decisions header damaged": dict(dec="xx" + R), "no result yesterday": dict(daily="\n".join(D.splitlines()[:-1]) + "\n")}.items(): print(name, n, "->", go(**c))
