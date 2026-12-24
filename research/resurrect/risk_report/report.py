"""FWD-RISK (PREREG_RISK.md): daily risk report for the FWD-V1 paper accounts. Reads public prices and FWD-V1's log. It trades nothing and nothing that trades may read it. Standard library only.

  report.py run      log today's risk numbers, score finished days, write REPORT.md
  report.py launch   freeze the rules (once)
  report.py verdict  the one comparison verdict, from 365 scored Bitcoin days
"""
import csv, datetime as dt, hashlib, io, json, math, os, random, subprocess, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); UTC = dt.timezone.utc; DAY = dt.timedelta(days=1); LOG = f"{HERE}/log"
MEASURES = ("improved", "three-day", "MINT today"); ACCOUNTS = ("version 1", "today's rules"); SOURCE = "claude/project-thread-1hg7pr"; V14 = "research/ideal/forward/v14/log"


# ---------------------------------------------------------------- inputs
def get(u):
    for i in range(5):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=25).read())
        except Exception as e: err = e; time.sleep(2 * 2 ** i)
    raise RuntimeError(f"{u.split('?')[0]}: {err}")
def btc_days(day, n=45):
    """{date: (variance, return)} of finished UTC days before `day`, from Coinbase hourly closes."""
    start = dt.datetime(day.year, day.month, day.day, tzinfo=UTC); a = start - n * DAY; c = {}
    while a < start:
        b = min(a + dt.timedelta(hours=300), start)
        for x in get(f"https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=3600&start={a:%Y-%m-%dT%H:%M:%SZ}&end={b - dt.timedelta(hours=1):%Y-%m-%dT%H:%M:%SZ}"): c[dt.datetime.fromtimestamp(x[0], UTC) + dt.timedelta(hours=1)] = float(x[4])
        a = b
    return hourly_to_days({t: v for t, v in c.items() if t <= start})
def hourly_to_days(c):
    """Closes keyed by the end of the hour. A day needs its closing price and at least 20 hours."""
    out = {}; T = sorted(c); g = {}
    for a, b in zip(T, T[1:]): g.setdefault((b - dt.timedelta(hours=1)).date(), []).append(math.log(c[b] / c[a]))
    for d, r in g.items():
        if len(r) >= 20 and dt.datetime(d.year, d.month, d.day, tzinfo=UTC) + DAY in c: out[d] = (sum(x * x for x in r), sum(r))
    return out
def gold_days(day):
    r = get("https://query1.finance.yahoo.com/v8/finance/chart/GLD?range=6mo&interval=1d")["chart"]["result"][0]; q = r["indicators"]["quote"][0]; adj = r["indicators"]["adjclose"][0]["adjclose"]
    return bars_to_days([(dt.datetime.fromtimestamp(t + r["meta"]["gmtoffset"], UTC).date(), o, h, l, c, a) for t, o, h, l, c, a in zip(r["timestamp"], q["open"], q["high"], q["low"], q["close"], adj) if None not in (o, h, l, c, a)], day)
def bars_to_days(B, day):
    out = {}; B = [b for b in B if b[0] < day]
    for p, (d, o, h, l, c, a) in zip(B, B[1:]): out[d] = (max(math.log(o * a / c / p[5]) ** 2 + math.log(h / l) ** 2 / (4 * math.log(2)), 1e-7), math.log(a / p[5]))
    return out
def fwd_v1():
    """FWD-V1's own rows, read from its branch. Read only."""
    if subprocess.run(["git", "-C", HERE, "fetch", "-q", "--depth=1", "origin", f"+refs/heads/{SOURCE}:refs/remotes/origin/{SOURCE}"], timeout=300).returncode: raise RuntimeError("could not fetch FWD-V1's branch")
    f = lambda n: list(csv.DictReader(io.StringIO(subprocess.run(["git", "-C", HERE, "show", f"origin/{SOURCE}:{V14}/{n}.csv"], capture_output=True, text=True, check=True).stdout))); return f("decisions"), f("daily")


# ---------------------------------------------------------------- the measures
def raw(measure, w, days, mint=None):
    """Variance forecast for the next day before the level correction. days: finished days only."""
    v = [days[d][0] for d in sorted(days)]
    if len(v) < 22: raise RuntimeError(f"only {len(v)} finished days")
    if measure == "MINT today": return mint ** 2 if mint else None
    if measure == "three-day": a = .5 ** (1 / 3); k = [a ** i for i in range(len(v))]; return sum(x * y for x, y in zip(reversed(v), k)) / sum(k)
    return math.exp(w[0] + w[1] * math.log(v[-1]) + w[2] * math.log(sum(v[-5:]) / 5) + w[3] * math.log(sum(v[-22:]) / 22))
def quantile(z, q): z = sorted(z); i = q * (len(z) - 1); j = int(i); return z[j] + (i - j) * (z[min(j + 1, len(z) - 1)] - z[j])
def limits(pairs, sb, sg):
    """Loss passed on 1 day in 20 and 1 in 100. sb, sg: size of a normal day's move of each part of the account."""
    x = [sb * a + sg * b for a, b in pairs]; return -min(quantile(x, .05), 0.), -min(quantile(x, .01), 0.)


# ---------------------------------------------------------------- log
def rows(n): f = f"{LOG}/{n}.csv"; return list(csv.DictReader(open(f))) if os.path.exists(f) else []
def append(n, R):
    f = f"{LOG}/{n}.csv"; new = not os.path.exists(f)
    with open(f, "a", newline="") as h: w = csv.DictWriter(h, list(R[0])); [w.writeheader()] if new else None; w.writerows(R)
def rules_hash(): return hashlib.sha256(b"".join(open(f"{HERE}/{f}", "rb").read() for f in ("report.py", "seed.json", "PREREG_RISK.md"))).hexdigest()[:16]
def truths(live):
    """First value seen for each finished day stays."""
    f = f"{LOG}/truth.json"; old = json.load(open(f)) if os.path.exists(f) else {}; start = json.load(open(f"{LOG}/launch.json"))["first_day"]
    for a, D in live.items(): old[a] = {str(d): list(v) for d, v in D.items() if str(d) >= start} | old.get(a, {})
    json.dump(old, open(f, "w"), indent=0, sort_keys=True); return old
def session(asset, day, truth):
    """The day a forecast was about: the same day for Bitcoin, the next session for gold."""
    return str(day) if asset == "btc" else min((d for d in truth["gold"] if d >= str(day)), default=None)
def scored(truth):
    """One row for each forecast whose day is finished; for gold only the last forecast before a session."""
    out = {}
    for r in rows("forecasts"):
        d = session(r["asset"], r["day"], truth)
        if d in truth[r["asset"]] and r["raw"]: v, x = truth[r["asset"]][d]; f = float(r["sd"]) ** 2; out[r["asset"], r["measure"], d] = dict(r, session=d, ratio=v / float(r["raw"]), score=v / f - math.log(v / f) - 1, z=x / float(r["sd"]))
    return [out[k] for k in sorted(out)]


# ---------------------------------------------------------------- one day
def forecast(day, live, mint, Q, seed):
    """Forecast rows and pairs. Uses finished days before `day` only."""
    F = {}; P = {}
    for m in MEASURES:
        z = {}
        for a in ("btc", "gold"):
            q = [r for r in Q if r["measure"] == m and r["asset"] == a]; k = (seed["assets"][a]["ratios"][m] + [r["ratio"] for r in q])[-250:]; f = raw(m, seed["assets"][a]["weights"], live[a], mint.get(a)); F[a, m] = (f, sum(k) / len(k), math.sqrt(f * sum(k) / len(k)) if f else None); z[a] = {r["session"]: r["z"] for r in q}
        P[m] = (seed["pairs"][m] + [[z["btc"][d], z["gold"][d]] for d in sorted(z["gold"]) if d in z["btc"]])[-500:]
    return F, P
def holdings(D, now):
    """Newest logged weights, each as a share of its half of the account."""
    D = [r for r in D if dt.datetime.fromisoformat(r["decision_utc"].replace("Z", "+00:00")) <= now]; last = {(r["model"], r["book"]): r for r in D}; H = {}
    for m, books in ((ACCOUNTS[0], [f"btc {h:02d}" for h in (0, 6, 12, 18)]), (ACCOUNTS[1], ["btc 00"])): H[m] = tuple(sum(float(last[m, b]["held_weight"]) if (m, b) in last else 0. for b in q) / len(q) for q in (books, ["gold"]))
    v = {a: float(last[ACCOUNTS[1], b]["volatility"]) for a, b in (("btc", "btc 00"), ("gold", "gold")) if (ACCOUNTS[1], b) in last}; return H, v
def account_rows(day, H, F, P):
    out = []; open_ = day.weekday() < 5
    for a in ACCOUNTS:
        for m in MEASURES:
            sb, sg = F["btc", m][2], F["gold", m][2]; wb, wg = H[a]
            if (wb and not sb) or (wg and open_ and not sg): continue
            x, y = .5 * wb * (sb or 0), .5 * wg * (sg or 0) * open_; l5, l1 = limits(P[m], x, y); out.append(dict(day=str(day), account=a, measure=m, btc_weight=round(wb, 6), gold_weight=round(wg, 6), normal_day=round(math.hypot(x, y), 8), loss_1_in_20=round(l5, 8), loss_1_in_100=round(l1, 8)))
    return out
def boot(x, L=20, B=5000):
    g = random.Random(1); n = len(x); k = n // L; m = sum(x) / n; s = [sum(sum(x[i:i + L]) for i in [g.randrange(n - L + 1) for _ in range(k)]) / (k * L) for _ in range(B)]; c = sum(s) / B; return m, math.sqrt(sum((v - c) ** 2 for v in s) / B), sum(v - c >= m for v in s) / B
def compare(Q, asset="btc"):
    S = {m: {r["session"]: r["score"] for r in Q if r["asset"] == asset and r["measure"] == m} for m in MEASURES}; d = sorted(set(S["improved"]) & set(S["three-day"])); return d, S


def write(day, now, H, F, A, Q, daily):
    p = lambda v: "no number" if v is None else f"{100 * abs(v):.2f}%"; T = {(r["account"], r["measure"]): r for r in A}; L = [f"# MINT paper risk report, {day:%d %B %Y}", "", f"Made {now:%d %b %Y %H:%M} UTC. Paper accounts only. **These numbers change no trade.**", "", "## How much each paper account could lose today", ""]
    if not any(any(h) for h in H.values()): L += ["Both accounts are fully in cash, so price moves can't hurt them today. The table returns when one of them holds something."]
    else: L += ["| Account | Holds | Measure | Normal day's move | Loss passed 1 day in 20 | Loss passed 1 day in 100 |", "|---|---|---|---|---|---|"]
    for a in ACCOUNTS if any(any(h) for h in H.values()) else ():
        for m in MEASURES:
            r = T.get((a, m)); w = f"{50 * H[a][0]:.0f}% Bitcoin, {50 * H[a][1]:.0f}% gold"; L.append(f"| {a} | {w} | {m} | " + (f"{p(float(r['normal_day']))} | {p(float(r['loss_1_in_20']))} | {p(float(r['loss_1_in_100']))} |" if r else "no number | no number | no number |"))
    L += ["", "## Expected size of the next move", "", "| Market | Improved | Three-day | MINT today |", "|---|---|---|---|"] + [f"| {n} | " + " | ".join(p(F[a, m][2]) for m in MEASURES) + " |" for a, n in (("btc", "Bitcoin, today"), ("gold", "Gold, next session"))]
    x, y = F["btc", "improved"][2], F["btc", "MINT today"][2]
    if y: L += ["", f"The improved measure puts Bitcoin's risk at {x / y:.2f} times the MINT today measure. All three measures get the same correction for past misses, so MINT today can differ slightly from the number MINT sizes with."]
    d, S = compare(Q); n = len(d); L += ["", "## Improved against three-day", "", f"{n} of 365 Bitcoin days scored."]
    if n >= 30:
        L += ["", "| Market | Days | Improved | Three-day | MINT today |", "|---|---|---|---|---|"]
        for a, nm in (("btc", "Bitcoin"), ("gold", "Gold")):
            e, U = compare(Q, a); mean = lambda m: f"{sum(U[m][k] for k in e if k in U[m]) / max(1, sum(k in U[m] for k in e)):.3f}"
            if e: L.append(f"| {nm} | {len(e)} | " + " | ".join(mean(m) for m in MEASURES) + " |")
        L += ["", "Lower is better. This is a running score, not a verdict."]
    else: L += ["Running scores appear after 30 days. The verdict comes at 365."]
    R = {r["day"]: r for r in daily}; hit = {(a, m): [0, 0] for a in ACCOUNTS for m in MEASURES}; alarm = []
    for r in rows("accounts"):
        if r["day"] in R: v = float(R[r["day"]][{"version 1": "candidate", "today's rules": "champion"}[r["account"]]]); b = v < -float(r["loss_1_in_100"]) and (float(r["btc_weight"]) or float(r["gold_weight"])) != 0; h = hit[r["account"], r["measure"]]; h[0] += bool(b); h[1] += 1; alarm += [f"{r['day']}, {r['account']}: lost {-100 * v:.2f}%, beyond the 1-in-100 limit of the {r['measure']} measure."] if b else []
    if any(h[1] for h in hit.values()): L += ["", "## Days beyond the 1-in-100 limit", "", "| Account | Measure | Times | Days |", "|---|---|---|---|"] + [f"| {a} | {m} | {h[0]} | {h[1]} |" for (a, m), h in hit.items()]
    L += ["", "Not covered: an exchange failure, and price gaps larger than any in the last 500 days used."]; open(f"{HERE}/REPORT.md", "w").write("\n".join(L) + "\n"); return alarm


def run():
    c = json.load(open(f"{LOG}/launch.json")); now = dt.datetime.now(UTC); day = now.date()
    if c["rules_hash"] != rules_hash(): raise SystemExit("RULES CHANGED")
    if str(day) < c["first_day"]: raise SystemExit("NOT STARTED")
    seed = json.load(open(f"{HERE}/seed.json")); live = dict(btc=btc_days(day), gold=gold_days(day))
    if day - DAY not in live["btc"]: raise SystemExit("NO PRICE YET: yesterday's Bitcoin close is not out")
    truth = truths(live)
    for a in live: live[a] |= {dt.date.fromisoformat(d): tuple(v) for d, v in truth[a].items() if d < str(day)}
    D, daily = fwd_v1(); H, mint = holdings(D, now); Q = scored(truth); F, P = forecast(day, live, mint, Q, seed); A = account_rows(day, H, F, P); done = any(r["day"] == str(day) for r in rows("forecasts"))
    if not done:
        append("forecasts", [dict(day=str(day), logged_utc=now.isoformat(timespec="seconds"), rules_hash=rules_hash(), asset=a, measure=m, newest_input=str(max(live[a])), raw="" if f is None else f"{f:.10g}", level=f"{l:.6f}", sd="" if s is None else f"{s:.8f}") for (a, m), (f, l, s) in F.items()])
        if A: append("accounts", A)
        for w in write(day, now, H, F, A, Q, daily): print("LIMIT PASSED", w)
    print("already logged today" if done else f"logged {day}", {f"{a} {m}": round(100 * s, 2) if s else None for (a, m), (_, _, s) in F.items()}, "holdings", H, "scored Bitcoin days", len(compare(Q)[0]))
def launch():
    if os.path.exists(f"{LOG}/launch.json"): raise SystemExit("already launched")
    json.dump(dict(rules_hash=rules_hash(), first_day=str(dt.datetime.now(UTC).date())), open(f"{LOG}/launch.json", "w")); print("launched", rules_hash())
def verdict():
    Q = scored(json.load(open(f"{LOG}/truth.json"))); d, S = compare(Q)
    if len(d) < 365: raise SystemExit(f"NO VERDICT YET: {len(d)} of 365 days")
    d = d[:365]; g, se, p = boot([S["three-day"][k] - S["improved"][k] for k in d]); print(f"VERDICT: gain {g:.4f} (error {se:.4f}), p {p:.4f}: " + ("the improved measure is more accurate" if p < .05 else "not shown to be better, so show the simpler three-day measure first") + ". This is about accuracy only and allows no trading use.")
if __name__ == "__main__":
    k = sys.argv[1] if len(sys.argv) > 1 else ""; {"run": run, "launch": launch, "verdict": verdict}.get(k, lambda: sys.exit(__doc__))()
