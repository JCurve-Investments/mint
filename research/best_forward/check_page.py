"""Checks docs/paper/best/calc.js: drives the frozen live.py through a past stretch with a fake clock into a scratch folder, then compares
every number the page shows with a separate count. The figures are practice data, never forward results.
usage: check_page.py <folder with live.py> <scratch folder>   (run replay_history.py first; it saves the past prices)"""
import datetime as real, json, os, subprocess, sys, types, contextlib, io, math
import numpy as np
sys.path.insert(0, sys.argv[1]); import live as L
K, U, out = L.K, real.timezone.utc, sys.argv[2]; HERE = os.path.dirname(os.path.abspath(__file__))
b = {real.datetime.fromisoformat(k): v for k, v in json.load(open("/tmp/mint_cb6.json")).items()}
END = 1714521600   # 1 May 2024
y = lambda s: {real.datetime.fromtimestamp(t + r["meta"]["gmtoffset"], U).date(): c for r in [L.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1=1546300800&period2={END}&interval=1d")["chart"]["result"][0]] for t, c in zip(r["timestamp"], r["indicators"]["quote"][0]["close"]) if c}
G, I = y("GC=F"), y("%5EIRX")
class Clock(real.datetime):
    t = None
    @classmethod
    def now(cls, tz=None): return cls.t
L.dt = K.dt = types.SimpleNamespace(datetime=Clock, date=real.date, timedelta=real.timedelta, timezone=real.timezone, time=real.time)
L.btc_prices = lambda s, days=300: {t: x for t, x in b.items() if s - real.timedelta(days=300) < t <= s}
L.quote = lambda: (b[Clock.t.replace(minute=0)] * .9998, b[Clock.t.replace(minute=0)] * 1.0002)
L.gold_closes = lambda s: {d: x for d, x in G.items() if s.date() - real.timedelta(days=730) < d < s.date()}
L.funding = lambda d: (round(math.sin(d.toordinal()) * 3 + 1, 2) / 1e4, 24); L.yahoo = lambda s, r: sorted(I.items())
h = L.rules_hash(); L.rules_hash = lambda: h; L.HERE, L.LOG, L.DATA = out, out + "/log", out + "/data"; os.makedirs(L.DATA); F0 = real.datetime(2023, 9, 20, 12, tzinfo=U)
K.init(L.LOG, dict(candidate=L.NEW, champion=L.OLD, rules_hash=h, start=str(F0.date()), first_slot=L.stamp(F0), slots_per_day=4))
true, parts, V = L.result, dict.fromkeys(("price", "costs", "funding", "upkeep", "interest"), 0.), [10000.]
def spy(day, bars, closes, fund, bill, R, first, booked):
    a = true(day, bars, closes, fund, bill, R, first, booked); c = lambda f, i: true(day, bars, closes, f, i, R, first, booked)["candidate"]; k = L.UPKEEP
    p = dict(funding=a["candidate"] - c(0., bill), interest=a["candidate"] - c(fund, 0.), costs=-a["cost_actual"]); L.UPKEEP = 0.; p["upkeep"] = a["candidate"] - c(fund, bill); L.UPKEEP = k; p["price"] = a["candidate"] - sum(p.values())
    for n in p: parts[n] += V[-1] * p[n]
    V.append(V[-1] * (1 + a["candidate"])); return a
L.result = spy
for i in range(220 * 4):
    Clock.t = Clock.fromtimestamp((F0 + i * L.H6).timestamp(), U) + real.timedelta(minutes=5)
    with contextlib.redirect_stdout(io.StringIO()): L.run()
D = K.read(L.LOG + "/daily.csv"); R = K.read(L.LOG + "/decisions.csv"); r = np.array([float(d["candidate"]) for d in D]); e = 1e4 * np.cumprod(1 + r); g = json.load(open(L.DATA + "/gold.json")); q = json.load(open(L.DATA + "/btc_6h.json")); last = real.date.fromisoformat(D[-1]["day"])
g0 = g[min(d for d in g if d >= str(F0.date()))]; g1 = g[max(d for d in g if d <= str(last))]; hb = .9992 * q[f"{last + real.timedelta(days=1)}T00:00:00Z"] / q[L.stamp(F0)]
mine = dict(value=e[-1], dd=100 * K.fall(r), sharpe=r.mean() / r.std() * 365 ** .5, days=len(r), champion=1e4 * np.prod([1 + float(d["champion"]) for d in D]), bills=1e4 * np.prod([1 + float(d["cash"]) for d in D]), hold_btc=1e4 * hb, hold_half=5e3 * hb + 5e3 * .9968 * g1 / g0, trades=sum(x["model"] == L.NEW and x["action"] != "none" for x in R), **parts)
js = """const c=require(process.argv[1]),f=require('fs'),d=process.argv[2],t=x=>f.readFileSync(d+'/'+x,'utf8'),m=c.build(c.csv(t('log/decisions.csv')),c.csv(t('log/daily.csv')),JSON.parse(t('log/config.json')),JSON.parse(t('data/btc_6h.json')),JSON.parse(t('data/gold.json'))),r=m.results;
console.log(JSON.stringify({value:r.best.value,dd:r.best.dd,sharpe:r.best.sharpe,days:r.best.days,champion:r.old.value,bills:r.bills.value,hold_btc:r.btc.value,hold_half:r.half.value,trades:m.log.filter(x=>x.trade).length,...m.parts}))"""
page = json.loads(subprocess.run(["node", "-e", js, os.path.abspath(f"{HERE}/../../docs/paper/best/calc.js"), out], capture_output=True, text=True, check=True).stdout); bad = 0
for k, v in mine.items(): ok = abs(v - page[k]) < .02; bad += not ok; print(f"{k:10s} separate count {v:12.4f}  page {page[k]:12.4f}  {'ok' if ok else 'DIFFERENT'}")
print("identity: parts add up to the profit", abs(sum(parts.values()) - (V[-1] - 1e4)) < 1e-6); sys.exit(bad)
