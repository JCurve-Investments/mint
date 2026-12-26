"""A made-up world for the frozen forward programs: invented prices, faked web, git and clock. Nothing here touches the network, and only copies of the programs are run.
MINT_FWD = folder that holds the clones 1hg7pr, 5ehhq1, xkvkx8, vfmj4x, sac4s0 (default /tmp/fw). MINT_PATCHED = a folder of the same shape whose files are laid over the copies (to try repairs)."""
import contextlib, datetime as T, gc, hashlib, importlib.util, io, json, math, os, random, shutil, subprocess, sys, tempfile, types, urllib.error
from zoneinfo import ZoneInfo
SRC = os.environ.get("MINT_FWD", "/tmp/fw"); PATCHED = os.environ.get("MINT_PATCHED", "")
UTC, NY, DAY, HOUR, H6 = T.timezone.utc, ZoneInfo("America/New_York"), T.timedelta(1), T.timedelta(hours=1), T.timedelta(hours=6)
V1 = "1hg7pr/research/ideal/forward"; L2 = "5ehhq1/research/dd/forward200"; REF = "xkvkx8/research/refine/forward"; MIX = "vfmj4x/research/grand3/forward_mix"; CRASH = "vfmj4x/research/grand3/record_job/log/crash"; CHK = "sac4s0/research/forward_checks"
FILES = [f"{V1}/tracker.py", f"{V1}/v14/live.py", f"{V1}/v14/FWD_V1_PREREG.md", f"{V1}/v14/log/config.json", *[f"{L2}/{x}" for x in ("long200.py", "tracker.py", "v14/live.py", "FWD_LONG200_PREREG.md", "log/config.json")],
         *[f"{REF}/{x}" for x in ("refined.py", "RULES.md", "log/frozen.json")], *[f"{MIX}/{x}" for x in ("mix.py", "RULES.md", "log/frozen.json")], *[f"{CHK}/{x}" for x in ("daily_check.py", "fingerprints.json")]]
at = lambda y, m, d, h=0, mi=0: T.datetime(y, m, d, h, mi, tzinfo=UTC)
day = T.date.fromisoformat

# ---------------------------------------------------------------- invented prices, the same in every case
T0 = at(2025, 11, 1); _r = random.Random(11); N = 24 * 1300; COIN = [60000.]
for i in range(N):
    d = i / 24 - 425                                                   # day 0 = 31 December 2026
    drift = .010 if -40 < d < 18 else -.012 if 18 <= d < 30 else .008 if 30 <= d < 60 else .0006
    COIN.append(COIN[-1] * math.exp(drift / 24 + _r.gauss(0, .022 / 24 ** .5)))
GOLD = {}; _g = 2500.; _d = T.date(2024, 6, 3)
while _d < T.date(2029, 6, 1):
    _g *= math.exp(_r.gauss(.0009, .008)); GOLD[_d] = round(_g, 2); _d += DAY
def coin(t): return COIN[int((t - T0).total_seconds() // 3600)]


def session(d):
    return d.weekday() < 5 and str(d) not in {"2026-11-26", "2026-12-25", "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18", "2027-07-05", "2027-09-06", "2027-11-25", "2027-12-24", "2028-01-17", "2028-02-21", "2028-04-14", "2028-05-29", "2028-06-19", "2028-07-04", "2028-09-04", "2028-11-23", "2028-12-25"}


class Clock(T.datetime):
    t = None
    @classmethod
    def now(cls, tz=None): return cls.fromtimestamp(cls.t.timestamp(), UTC)


class Refused(Exception): pass


class World:
    """faults: list of functions (kind, info, answer) -> answer. kind: coin1h, coin6h, ticker, funding, mark, yahoo:<symbol>, fred"""
    def __init__(self, base=None, name="case"):
        self.dir = tempfile.mkdtemp(prefix=name + "_", dir=os.environ.get("MINT_SCRATCH") or None); self.faults = []; self.said = []; self.gone = set(); self.frozen_up = None; self.shift = T.timedelta(0); self.mod = {}
        if base: shutil.copytree(base, self.dir, dirs_exist_ok=True)
        else:
            for f in FILES:
                src = f"{PATCHED}/{f}" if PATCHED and os.path.exists(f"{PATCHED}/{f}") else f"{SRC}/{f}"; os.makedirs(os.path.dirname(f"{self.dir}/{f}"), exist_ok=True); shutil.copy(src, f"{self.dir}/{f}")
            for p in (f"{V1}/v14", L2):
                os.makedirs(f"{self.dir}/{p}/data", exist_ok=True)
                K = self.load("tracker", f"{SRC}/{V1}/tracker.py")
                for n, cols in (("decisions", K.DECISION), ("daily", K.DAILY)): open(f"{self.dir}/{p}/log/{n}.csv", "w", newline="").write(",".join(cols) + "\r\n")
            os.makedirs(f"{self.dir}/{CRASH}", exist_ok=True); os.makedirs(f"{self.dir}/{CHK}/log", exist_ok=True)
            if PATCHED: self.refreeze()
    def refreeze(self):
        """only when a repair is tried: the copies' own frozen marks follow the patched text"""
        sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
        f = f"{self.dir}/{REF}"; json.dump(dict(files={n: sha(f"{f}/{n}") for n in ("RULES.md", "refined.py")}), open(f"{f}/log/frozen.json", "w"))
        f = f"{self.dir}/{MIX}"; json.dump({n: sha(f"{f}/{n}") for n in ("RULES.md", "mix.py")}, open(f"{f}/log/frozen.json", "w"))
        self.pins = {}
        for p, names in ((V1, ("v14/live.py", "tracker.py", "v14/FWD_V1_PREREG.md")), (L2, ("long200.py", "v14/live.py", "tracker.py", "FWD_LONG200_PREREG.md"))):
            h = hashlib.sha256(b"".join(open(f"{self.dir}/{p}/{x}", "rb").read() for x in names)).hexdigest()[:16]; c = f"{self.dir}/{p}/{'v14/' if p == V1 else ''}log/config.json"; z = json.load(open(c)); z.pop("frozen"); z["rules_hash"] = h; z["frozen"] = hashlib.sha256(json.dumps(z, sort_keys=True).encode()).hexdigest()[:16]; json.dump(z, open(c, "w"), indent=1)
    def close(self): shutil.rmtree(self.dir, ignore_errors=True)
    # ------------------------------------------------------------ modules
    def load(self, name, path):
        s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); sys.modules[name] = m; s.loader.exec_module(m); return m
    def shims(self, m):
        w = self
        class R:
            def __init__(s, b): s.b = b
            def read(s): return s.b
            def __enter__(s): return s
            def __exit__(s, *a): return False
        def urlopen(u, timeout=0):
            x = w.web(u.full_url if hasattr(u, "full_url") else u)
            return R(x if isinstance(x, bytes) else json.dumps(x).encode())
        import urllib.request as q
        m.urllib = types.SimpleNamespace(request=types.SimpleNamespace(Request=q.Request, urlopen=urlopen), error=urllib.error)
        if hasattr(m, "time"): m.time = types.SimpleNamespace(sleep=lambda s: None, time=lambda: Clock.t.timestamp())
    def program(self, k):
        if k in self.mod: return self.mod[k]
        sys.dont_write_bytecode = True; path = list(sys.path)
        shim = types.SimpleNamespace(datetime=Clock, date=T.date, timedelta=T.timedelta, timezone=T.timezone, time=T.time)
        if k in ("v1", "l2"):
            for n in ("tracker", "live", "long200"): sys.modules.pop(n, None)
            m = self.load("live" if k == "v1" else "long200", f"{self.dir}/{V1}/v14/live.py" if k == "v1" else f"{self.dir}/{L2}/long200.py"); L = m if k == "v1" else m.L
            self.shims(L); L.dt = L.K.dt = m.dt = shim; m._L = L
            for n in ("tracker", "live", "long200"): sys.modules.pop(n, None)
        elif k == "ref":
            m = self.load("refined_copy", f"{self.dir}/{REF}/refined.py"); self.shims(m); m.datetime = Clock; m.git = lambda *a: self.git(m, *a)
            if PATCHED: self.pin(m)
        elif k == "mix":
            m = self.load("mix_copy", f"{self.dir}/{MIX}/mix.py"); self.shims(m); m.datetime = Clock; m.clock = lambda: Clock.now(); m.git = lambda *a, ok=True: self.git(m, *a); m.fred = self.fred
            if PATCHED: self.pin(m)
        elif k == "check":
            m = self.load("check_copy", f"{self.dir}/{CHK}/daily_check.py"); m.git = self.checkgit; m.dt = shim; m.FUNDS = "/nonexistent/"; m.RULES = {b: [f for f in L if f"{b}/{f}" in FILES] for b, L in m.RULES.items() if b in ("1hg7pr", "5ehhq1", "vfmj4x", "xkvkx8")}
        sys.path[:] = path; self.mod[k] = m; return m
    def pin(self, m):
        for T_, p in ((m.V1, f"{V1}/v14"), (m.L2, L2)): T_["rules"] = json.load(open(f"{self.dir}/{p}/log/config.json"))["rules_hash"]
    # ------------------------------------------------------------ sources
    def web(self, u):
        now = Clock.t - self.shift                                     # the world's own time; the container's clock may be off by `shift`
        if "ticker" in u: k, x = "ticker", (lambda p: dict(bid=str(round(p * .9999, 2)), ask=str(round(p * 1.0001, 2))))(coin(now))
        elif "candles" in u:
            g = int(u.split("granularity=")[1].split("&")[0]); a, b = (int(T.datetime.fromisoformat(u.split(z + "=")[1].split("&")[0].replace("Z", "+00:00")).timestamp()) for z in ("start", "end")); k = "coin1h" if g == 3600 else "coin6h"; x = []
            for t in range(a - a % g, b + 1, g):
                if t > now.timestamp(): break
                e = min(t + g, int(now.timestamp()) // 3600 * 3600); p = coin(T.datetime.fromtimestamp(e, UTC)); x.append([t, p * .99, p * 1.01, p, p, 5.])
            x = x[::-1][:300]
        elif "historical-funding" in u:
            k = "funding"; t = now.replace(minute=0, second=0, microsecond=0); x = dict(rates=[dict(timestamp=(t - i * HOUR).strftime("%Y-%m-%dT%H:%M:%SZ"), relativeFundingRate=(1 + ((t - i * HOUR).day % 5)) * 2e-6) for i in range(24 * 130)])
        elif "charts/v1/mark" in u:
            k = "mark"; a, b = int(u.split("from=")[1].split("&")[0]), int(u.split("to=")[1]); x = dict(candles=[])
            for t in range(a, b + 1, 3600):
                if t <= now.timestamp(): o, c = (coin(T.datetime.fromtimestamp(z, UTC)) * 1.0004 for z in (t, t + 3600)); x["candles"].append(dict(time=t * 1000, open=str(o), high=str(max(o, c) * 1.002), low=str(min(o, c) * .998), close=str(c)))
        elif "yahoo" in u: k, x = self.yahoo(u, now)
        else: raise AssertionError(u)
        for f in self.faults: x = f(k, dict(url=u, now=now), x)
        if isinstance(x, Exception): raise x
        return x
    def yahoo(self, u, now):
        s = u.split("/chart/")[1].split("?")[0].replace("%3D", "=").replace("%5E", "^"); d = now.astimezone(NY).date(); a = d - T.timedelta(730)
        if "period1" in u: a, d = (T.datetime.fromtimestamp(int(u.split(z + "=")[1].split("&")[0]), NY).date() for z in ("period1", "period2")); d = min(d - DAY, now.astimezone(NY).date())
        elif "3mo" in u: a = d - T.timedelta(92)
        ts, c = [], []; h = T.time(0) if s in ("GC=F", "BTC=F") else T.time(9, 30)
        while a <= d:
            t = T.datetime.combine(a, h, NY)
            if session(a) and t <= now:
                q = coin(min(T.datetime.combine(a, T.time(16), NY).astimezone(UTC), now)); g = GOLD[a]
                ts.append(int(t.timestamp())); c.append({"GC=F": g, "BTC=F": q * 1.006, "IBIT": q / 1800, "FBTC": q / 1150, "BITI": 2e6 / q, "GLDM": g / 50, "IAUM": g / 100, "PHYS": g / 130, "SHRIX": 9 + (a.toordinal() - 739600) * .001, "^IRX": 3.8 + (a.day % 3) / 100}[s])
            a += DAY
        return "yahoo:" + s, dict(chart=dict(result=[dict(meta=dict(gmtoffset=int(now.astimezone(NY).utcoffset().total_seconds())), timestamp=ts, indicators=dict(quote=[dict(close=c)]))]))
    def fred(self, a, b):
        now = Clock.t - self.shift; o = "observation_date,DTB3\n"; d = a
        while d < min(b, now.date()): o += f"{d},{4.0 if session(d) else ''}\n" if d.weekday() < 5 else ""; d += DAY
        for f in self.faults: o = f("fred", dict(now=now), o)
        return o
    # ------------------------------------------------------------ git
    def path(self, branch): return f"{self.up(branch)}/{branch.split('-')[-1]}"
    def up(self, branch): return self.frozen_up(Clock.t) if self.frozen_up else self.dir
    def git(self, m, *a):
        if a[0] == "fetch":
            if any(g in a[-1] for g in self.gone): raise m.Late("git fetch: couldn't find remote ref")
            return ""
        r, f = a[1].split(":", 1); b = r.split("/")[-1]
        try: return open(f"{self.up(b)}/{b}/{f}", newline="").read()
        except OSError: raise m.Late(f"git show: {f}")
    def checkgit(self, *a, ok=True):
        if a[0] == "fetch": return ""
        if a[0] == "log": return Clock.t.isoformat()
        if a[0] == "show":
            r, f = a[1].split(":", 1); p = f"{self.dir}/{r.split('-')[-1].split('/')[-1]}/{f}"; return open(p, newline="").read() if os.path.isfile(p) else ""
        if a[1] == "-r":
            root = f"{self.dir}/{a[3].split('-')[-1].split('/')[-1]}"; return "\n".join(sorted(os.path.relpath(os.path.join(z, y), root) for z, _, q in os.walk(f"{root}/{a[4]}") for y in q))
        p = f"{self.dir}/{a[1].split('-')[-1].split('/')[-1]}/{a[2]}"; return f"100644 blob {(lambda x: hashlib.sha1(b"blob %d\0" % len(x) + x).hexdigest())(open(p, "rb").read())}\t{a[2]}" if os.path.isfile(p) else ""
    # ------------------------------------------------------------ running
    def run(self, k, t, cmd="run"):
        """one run of one program at time t; returns what it said, and how it ended: ok, STOP (SystemExit) or CRASH"""
        Clock.t = t + self.shift; b = io.StringIO(); end = "ok"; m = self.program(k)
        try:
            with contextlib.redirect_stdout(b):
                r = getattr(m, "cmd_run" if k == "check" else cmd)()
        except SystemExit as e: end = "STOP"; b.write(f"\n{e}")
        except Exception as e: end = "CRASH"; b.write(f"\n{type(e).__name__}: {e}")
        if k == "ref": gc.collect()                                    # a real run ends with its process and lets go of its lock
        o = b.getvalue().strip(); self.said.append((str(t)[:16], k, end, o)); return end, o
    def go(self, a, b, ups=True, skip=(), refs=True, mixs=True, crash=True):
        """the timetable from a to b: both tests every 6 hours, MIX 12:44, REF 12:55. skip: a function (program, time) -> True"""
        t = a.replace(minute=0); skip = skip or (lambda k, t: False)
        while t < b:
            if ups and t.hour % 6 == 0:
                for k, first, mi in (("v1", at(2026, 12, 23, 12), 4), ("l2", at(2026, 12, 24, 18), 9)):
                    if t >= first and not skip(k, t): self.run(k, t + T.timedelta(minutes=mi))
            if t.hour == 12:
                if crash: self.crashline(t)
                if mixs and not skip("mix", t): self.run("mix", t + T.timedelta(minutes=44))
                if refs and not skip("ref", t): self.run("ref", t + T.timedelta(minutes=55))
            t += H6
    def crashline(self, t):
        f = f"{self.dir}/{CRASH}/{t:%Y-%m}.jsonl"; n = sum(len(open(f"{self.dir}/{CRASH}/{x}").readlines()) for x in os.listdir(f"{self.dir}/{CRASH}")); open(f, "a").write(json.dumps(dict(n=n + 1, type="run", ok=True, to_minute=int(t.timestamp() // 60) - 60)) + "\n")
    # ------------------------------------------------------------ reading
    def rows(self, k):
        import csv
        f = {"ref": f"{REF}/log/daily.csv", "mix": f"{MIX}/log/daily.csv", "v1": f"{V1}/v14/log/daily.csv", "l2": f"{L2}/log/daily.csv", "v1d": f"{V1}/v14/log/decisions.csv", "l2d": f"{L2}/log/decisions.csv"}[k]; f = f"{self.dir}/{f}"
        return list(csv.DictReader(open(f, newline=""))) if os.path.exists(f) else []
    def eq(self, k, book, d=None): R = [r for r in self.rows(k) if r["book"] == book and (d is None or r["day"] <= str(d))]; return float(R[-1]["equity"]) if R else None
    def notes(self, k, book): return {r["day"]: r["note"] for r in self.rows(k) if r["book"] == book and r["note"]}
    def heard(self, k, end=None): return [x for x in self.said if x[1] == k and (end is None or x[2] == end)]
    def outside(self, t):
        """the daily outside check on the four tests only"""
        e, o = self.run("check", t); assert e == "ok", o; keep = ("FWD-V1", "FWD-LONG200", "FWD-MIX", "FWD-REFINED", "Rule files", "Logged rows"); out = []
        for l in o.splitlines():
            if l.startswith(("NEW", "OLD")) and l.split(None, 1)[1].split(" |")[0].strip().replace(" result", "").replace(" prices", "") in keep and not (PATCHED and "Rule files" in l):
                out.append(l)
        return out
class Base:
    """the run without a fault, with a copy of everything kept for each day at 14:00"""
    def __init__(self, end=at(2027, 2, 6)):
        self.w = World(name="base"); self.end = end; self.w.go(at(2026, 12, 23, 12), at(2026, 12, 31)); d = at(2026, 12, 31); self.dirs = {}
        while d < end: self.w.go(d, d + 3 * H6); self.keep(d); self.w.go(d + 3 * H6, d + DAY); d += DAY
    def keep(self, d): x = tempfile.mkdtemp(prefix="day_", dir=os.environ.get("MINT_SCRATCH") or None); shutil.copytree(self.w.dir, x, dirs_exist_ok=True); self.dirs[d.date()] = x
    def fork(self, d):
        """a world as it stood on day d at 14:00"""
        return World(self.dirs[day(str(d))], "fork")
    def upstream(self, w):
        """REF and MIX alone: the upstream logs are those of the clean run at the clock's day"""
        w.frozen_up = lambda t: self.dirs[t.date()]; return w
    def close(self): self.w.close(); [shutil.rmtree(x, ignore_errors=True) for x in self.dirs.values()]
def points(a, b): return 100 * (a / b - 1)
