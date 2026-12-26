#!/usr/bin/env python3
"""Daily check, from outside, that every paper test and collection really ran (approved by AP, 24 Dec 2026).

  python3 -B research/forward_checks/daily_check.py run      # fetch every branch it needs, check, add rows to log/checks.csv
  python3 -B research/forward_checks/daily_check.py freeze   # only when AP approved a rule change: rewrite fingerprints.json

It reads other branches and changes nothing there. For each test it asks three things:
  1. does every row that should exist by now exist, and was it saved on its own day;
  2. are the rule files, programs and fitted settings still the ones in fingerprints.json;
  3. are yesterday's logged rows still there, unchanged (only for logs that may only grow).
It shows no profit and judges no result. NEW marks a problem not already found in the last days; only those need a message.
"""
import csv, datetime as dt, hashlib, io, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
LOG, FP, SEEN = (os.path.join(HERE, x) for x in ("log/checks.csv", "fingerprints.json", "log/rows_seen.json"))
FUNDS = "/mnt/project-files/fund_sizes/"
UTC, DAY = dt.timezone.utc, dt.timedelta(days=1)
B = "claude/project-thread-"
# Days without a normal New York close. Gold and US-share rows are not expected for them. Extend before 2028.
CLOSED = {"2026-12-25", "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18", "2027-07-05", "2027-09-06",
          "2027-11-25", "2027-12-24", "2028-01-01"}
EARLY = {"2026-12-24", "2027-11-26"}      # New York closes at 13:00, before the gold-options run at 14:22, so there is no snapshot
V1, L200, HYB, SH = "research/ideal/forward/v14/", "research/dd/forward200/", "research/hybrid/forward/", "research/v3/shadow/"
CAR, ONE, DIPS, ORD = "research/hybrid/carry/forward/", "research/hybrid/carry/forward2/", "research/confidence/dips_forward/", "research/intel1/orders_live/"
RISK, VOL, BRK, PIC = "research/resurrect/risk_report/", "research/volopt/fwdvol/", "research/breakthrough/forward/", "research/tech1/forward/"
MON, RES, REG = "research/p226/monthend_forward/", "research/grand/forward_reserve/", "research/grand/forward_regulated/"
RES2, MIX, JOB = "research/grand/forward_reserve2/", "research/grand3/forward_mix/", "research/grand3/record_job/"
REF, ALARM, CMP = "research/refine/forward/", "research/refine/alarm/", "research/compare/forward/"
LRN, PRE = "research/intelligence/", "research/compare/early/"
# branch -> files that must not change
RULES = {
    "1hg7pr": [V1 + "FWD_V1_PREREG.md", V1 + "live.py", V1 + "log/config.json", "research/ideal/forward/tracker.py"],
    "5ehhq1": [L200 + x for x in ("FWD_LONG200_PREREG.md", "long200.py", "tracker.py", "v14/live.py", "log/config.json")],
    "evowtm": [HYB + x for x in ("FWD_HYB_PREREG.md", "fwd_hybrid.py", "score.py", "launch.json", "params/btc_HYBF.json", "params/gold_HYBF.json", "params/gold_HYB.json")]
              + [SH + x for x in ("FORWARD_SHADOW_PREREG.md", "shadow.py", "frozen_model.json")]
              + ["research/hybrid/engine/hybrid.py", "research/v3/unified/u3.py", "research/timemachine/sim.py", "research/v2/p1/shock.py",
                 "research/timemachine/data/pit.py", "research/hybrid/engine/out/nomination.json"],
    "ee9zkn": [CAR + x for x in ("FWD_CARRY_PREREG.md", "carry_fwd.py", "launch.json")] + [ONE + x for x in ("FWD_ONEBOOK2_PREREG.md", "onebook2.py", "launch.json")],
    "5zn00n": [DIPS + x for x in ("FWD_DIPS_PREREG.md", "dips.py", "evaluate.py")] + [ORD + x for x in ("PREREG_ORDERS.md", "RULES.txt", "orders.py", "evaluate.py")],
    "1h8l8y": [RISK + x for x in ("PREREG_RISK.md", "report.py", "seed.json", "log/launch.json")],
    "mqm673": [VOL + x for x in ("FWD_VOL_PREREG.md", "fwdvol.py", "params.json", "launch.json")],
    "c02dwl": [BRK + x for x in ("FWD_BRK_PREREG.md", "brk_fwd.py", "launch.json")],
    "2rwvad": [PIC + x for x in ("FWD_PIC_PREREG.md", "reader.py", "evaluate.py", "markets.csv", "weights.npz")],
    "1c393d": [MON + x for x in ("FWD_MONTHEND_PREREG.md", "monthend.py")],
    "vfmj4x": [RES + x for x in ("RULES.md", "reserve.py", "log/frozen.json")] + [REG + x for x in ("RULES.md", "regulated.py", "log/frozen.json")]
              + [RES2 + x for x in ("RULES.md", "reserve.py", "log/frozen.json")] + [MIX + x for x in ("RULES.md", "mix.py", "log/frozen.json")]
              + [JOB + x for x in ("bids/record_fixed.py", "crash/record_fixed.py", "log/frozen.json")],
    "xkvkx8": [REF + x for x in ("RULES.md", "refined.py", "log/frozen.json")],
    "vwnqja": [CMP + x for x in ("RULES.md", "compare.py", "refined.py", "mix.py", "log/frozen.json")] + [PRE + x for x in ("RULES.md", "early.py", "log/frozen.json")],
    "9qlxga": [LRN + x for x in ("core.py", "forecast.py", "learner.py", "walk.py", "stream.py", "mistakes.py", "score.py", "live.py", "measure.py", "STANDARD.md", "standards.json",
                                 "data/btc_past.json", "data/gold_past.json", "live/config.json", "early/config.json")],
}
OTHER = ["x4xtlq", "egg5ej", "gk1a1j", "tjn2iv"]
GROW_ONLY = [("1hg7pr", V1 + "log/decisions.csv"), ("5ehhq1", L200 + "log/decisions.csv"), ("1hg7pr", V1 + "log/daily.csv"), ("5ehhq1", L200 + "log/daily.csv"), ("evowtm", HYB + "log/journal.csv"), ("evowtm", SH + "log/decisions.csv"),
             ("ee9zkn", CAR + "log/decisions.csv"), ("ee9zkn", ONE + "log/decisions.csv"), ("5zn00n", DIPS + "log/decisions.csv"),
             ("vfmj4x", RES2 + "log/daily.csv"), ("vfmj4x", MIX + "log/inputs.csv"), ("vfmj4x", MIX + "log/daily.csv"),
             ("xkvkx8", REF + "log/inputs.jsonl"), ("xkvkx8", REF + "log/daily.csv"), ("xkvkx8", ALARM + "log/checks.csv"),
             *(("vwnqja", CMP + "log/" + x) for x in ("decisions.csv", "trend_daily.csv", "core_daily.csv", "trend_trades.csv", "core_trades.csv", "trend_inputs.jsonl", "core_inputs.jsonl")),
             *(("9qlxga", LRN + f"live/{x}.jsonl") for x in ("inputs", "sizes", "forecasts", "daily", "lessons", "faults", "looks")),
             *(("9qlxga", LRN + f"early/{x}.jsonl") for x in ("inputs", "sizes", "forecasts", "daily", "lessons", "faults", "opening"))]
GROW_DIRS = [("vfmj4x", JOB + "log/bids"), ("vfmj4x", JOB + "log/crash"),      # one file a month, each may only grow
             ("vwnqja", PRE + "log/early"), ("vwnqja", PRE + "log/official")]


def git(*a, ok=True):
    r = subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True, timeout=900)
    if r.returncode and ok:
        raise RuntimeError(r.stderr.strip()[-200:])
    return r.stdout if r.returncode == 0 else ""


ref = lambda b: "refs/remotes/origin/" + (b if b == "main" else B + b)  # noqa: E731
show = lambda b, p: git("show", f"{ref(b)}:{p}", ok=False)  # noqa: E731
rows = lambda b, p: list(csv.DictReader(io.StringIO(show(b, p))))  # noqa: E731
files = lambda b, p: git("ls-tree", "-r", "--name-only", ref(b), p, ok=False).split()  # noqa: E731


def fetch():
    bad = []
    for b in [*RULES, *OTHER, "main"]:
        for k in range(3):
            try:
                git("fetch", "-q", "--depth=1", "--filter=blob:none", "origin", f"+refs/heads/{b if b == 'main' else B + b}:{ref(b)}")
                break
            except Exception as e:  # noqa: BLE001
                if k == 2:
                    bad.append(f"{b}: {e}")
    return bad


def traded(d):
    return d.weekday() < 5 and d.isoformat() not in CLOSED


def six_hourly(first, now, grace=75):
    t, out = dt.datetime.fromisoformat(first), []
    while t + dt.timedelta(minutes=grace) <= now:
        if now - t < dt.timedelta(hours=30):
            out.append(t.strftime("%Y-%m-%dT%H:%M:%SZ"))
        t += dt.timedelta(hours=6)
    return out


def odd(b, f, far):
    """prices kept by a test, of its last ten marks, that are no price or lie far from the one before"""
    try:
        px = {k: float(v) for k, v in json.loads(show(b, f)).items()}
    except (AttributeError, TypeError, ValueError):
        return [f"{f.split('/')[-1]} can't be read"]
    k = sorted(px)
    return [f"{b} {px[b]}" for a, b in list(zip(k, k[1:]))[-10:] if not (px[b] > 0 and px[a] > 0 and abs(px[b] / px[a] - 1) <= far)]


def checks(now):
    """Yield (test, what is missing or '') for everything expected by `now` (built for a run at about 13:20 UTC)."""
    D, Y = now.date(), now.date() - DAY
    d, y = D.isoformat(), Y.isoformat()
    miss = lambda want, have: ", ".join(str(w) for w in want if w not in have)  # noqa: E731
    for name, b, p, first in (("FWD-V1", "1hg7pr", V1, "2026-12-23T12:00:00+00:00"), ("FWD-LONG200", "5ehhq1", L200, "2026-12-24T18:00:00+00:00")):
        R = rows(b, p + "log/decisions.csv")
        yield name, miss(six_hourly(first, now), {r["decision_utc"] for r in R})
        yield name + " result", miss([y], {r["day"] for r in rows(b, p + "log/daily.csv")})
        yield name + " prices", ", ".join(odd(b, p + "data/btc_6h.json", .25) + odd(b, p + "data/gold.json", .10))
    H = {(r["date"], r["asset"], r["model"]) for r in rows("evowtm", HYB + "log/journal.csv")}
    S = {(r["date"], r["strategy"]) for r in rows("evowtm", SH + "log/decisions.csv")}
    gold = traded(Y)                     # gold gets a decision after each New York session
    yield "FWD-HYB Bitcoin", miss([(d, "btc", m) for m in ("HYBF", "QNT", "BH")], H)
    yield "FWD-HYB gold", miss([(d, "gold", m) for m in ("HYB", "HYBF", "QNT", "BH")], H) if gold else ""
    yield "SH-1 and SH-2", miss([(d, s) for s in ("C_btc", "R_btc", "ML_btc", "MLL_btc")], S)
    yield "FWD-CARRY", miss([d], {r["date"] for r in rows("ee9zkn", CAR + "log/decisions.csv")})
    if d >= "2026-12-25":
        R = {r["date"]: r for r in rows("ee9zkn", ONE + "log/decisions.csv")}
        yield "FWD-ONEBOOK2", d if d not in R else ("" if R[d]["w_source"] == "journal" else f"{d} used an {R[d]['w_source']} of Hybrid's Bitcoin position")
    yield "FWD-DIPS", miss([(d, "BTC")], {(r["slot"], r["asset"]) for r in rows("5zn00n", DIPS + "log/decisions.csv")})
    want = [f"{x.isoformat()}T{h:02d}" for x in (Y, D) for h in ((6, 18) if x.day % 2 == 0 else (0, 12))
            if x.isoformat() >= "2026-12-24" and dt.datetime(x.year, x.month, x.day, h, 45, tzinfo=UTC) < now]
    yield "FWD-ORDERS", miss(want, {r["run"][:13] for r in rows("5zn00n", ORD + "log/snapshots.csv")})
    yield "FWD-RISK", miss([(d, "btc")], {(r["day"], r["asset"]) for r in rows("1h8l8y", RISK + "log/forecasts.csv")})
    yield "FWD-VOL", miss([d], {r["date"] for r in rows("mqm673", VOL + "log/forecasts.csv")})
    yield "FWD-BRK", miss([(y, "btc")], {(r["date"], r["asset"]) for r in rows("c02dwl", BRK + "log/forecasts.csv")})
    wed = D - DAY * ((D.weekday() - 2) % 7)
    wed = wed if D - wed >= 2 * DAY else wed - 7 * DAY
    yield "FWD-PIC", miss([f"{PIC}log/{wed}.csv"], files("2rwvad", PIC + "log")) if wed.isoformat() >= "2026-12-23" else ""
    m = d[:7] if D.day >= 29 else (D.replace(day=1) - DAY).isoformat()[:7]
    yield "FWD-MONTHEND", miss([m], {r["month"] for r in rows("1c393d", MON + "log/decisions.csv")}) if m >= "2026-12" else ""
    last = D.replace(day=1) - DAY         # last complete month
    if D.day >= 8 and last.isoformat() >= "2027-01-31":
        yield "FWD-RESERVE", miss([last.isoformat()], {r.get("day") or r.get("date") for r in rows("vfmj4x", RES + "log/daily.csv")})
        yield "FWD-RESERVE2", miss([last.isoformat()], {r["day"] for r in rows("vfmj4x", RES2 + "log/daily.csv")})
    if D.isoformat() >= "2027-01-25" and D.day >= 25:
        yield "FWD-REGULATED", "" if any((r["day"][:7] == d[:7]) for r in rows("vfmj4x", REG + "log/daily.csv")) else f"no day of {d[:7]}"
    if d >= "2027-01-06":                 # a Friday T-bill rate appears on Monday evening, or a day later after a holiday; New Year moves the first row to 5 January
        yield "FWD-MIX", "" if any(r["day"] >= (D - 4 * DAY).isoformat() for r in rows("vfmj4x", MIX + "log/daily.csv")) else f"no row since {(D - 4 * DAY).isoformat()}"
    if d >= "2027-01-06":                 # a late price source may hold a day back for 3 days
        yield "FWD-REFINED", "" if any(r["day"] >= (D - 4 * DAY).isoformat() for r in rows("xkvkx8", REF + "log/daily.csv")) else f"no row since {(D - 4 * DAY).isoformat()}"
    mark = lambda h: (now - dt.timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M:%SZ")  # noqa: E731
    for name, folder, t0, t1 in (("FWD-EARLY", PRE + "log/early/", "2026-12-26T18:00:00Z", "2027-01-01T00:00:00Z"), ("FWD-COMPARE", CMP + "log/", "2027-01-01T00:00:00Z", "9999")):
        if not t0[:10] < d <= t1[:10]:
            continue                      # full trend copies each FWD-LONG200 decision within the hour; one that FWD-LONG200 missed is not made up
        R = rows("vwnqja", folder + "decisions.csv")
        have = {(r["decision_utc"], r["book"]) for r in R if r["account"].startswith("full trend")}
        want = [(r["decision_utc"], r["book"]) for r in rows("5ehhq1", L200 + "log/decisions.csv")
                if r["model"] == "200-day rule" and max(mark(31), t0) <= r["decision_utc"] <= mark(7) and r["decision_utc"] < t1]
        yield name + " full-trend decisions", miss(want, have)
        yield name + " CORE decision", miss([y], {r["session"] for r in R if r["account"].startswith("refined CORE")}) if gold and y not in EARLY else ""
    newest = lambda f: max((r["day"] for r in rows("vwnqja", PRE + f"log/{f}_daily.csv")), default="")  # noqa: E731
    if "2026-12-29" <= d <= "2027-01-10":  # six days, 26 to 31 December, then complete
        far = min((D - 3 * DAY).isoformat(), "2026-12-31")
        yield "FWD-EARLY accounts", ", ".join(f"{f}: no row since {far}" for f in ("trend", *(f"{a}_{v}" for a in ("mint", "growth", "full") for v in ("bitcoin", "gold")), "mint_combined") if newest("early/" + f) < far)
        far = min((D - 5 * DAY).isoformat(), "2026-12-31")
        yield "FWD-EARLY CORE", ", ".join(f"{f}: no row since {far}" for f in ("core", "core_bitcoin", "core_gold") if newest("early/" + f) < far) if far >= "2026-12-28" else ""
    if d >= "2027-01-08":                 # reads what FWD-COMPARE saved
        far = D - 6 * DAY
        bad = [f"{a}_{v}: no row since {far}" for a in ("mint", "growth", "full") for v in ("bitcoin", "gold") if newest(f"official/{a}_{v}") < far.isoformat()]
        while not traded(far):
            far -= DAY
        yield "One-market accounts", ", ".join(bad + [f"core_{v}: no row since {far}" for v in ("bitcoin", "gold") if far.isoformat() >= "2027-01-04" and newest(f"official/core_{v}") < far.isoformat()])
    if d >= "2027-01-07":                 # reads FWD-REFINED and FWD-MIX, so one day more than theirs
        far = D - 5 * DAY
        T = rows("vwnqja", CMP + "log/trend_daily.csv")
        yield "FWD-COMPARE trend accounts", ", ".join(f"{a}: no row since {far}" for a in ("refined GROWTH", "full trend") if not any(r["account"].startswith(a) and r["day"] >= far.isoformat() for r in T))
        while not traded(far):            # CORE has rows on New York sessions only
            far -= DAY
        late = far.isoformat() >= "2027-01-04" and not any(r["day"] >= far.isoformat() for r in rows("vwnqja", CMP + "log/core_daily.csv"))
        yield "FWD-COMPARE CORE", f"no row since {far}" if late else ""
    learn = lambda f, k="live": [json.loads(x) for x in show("9qlxga", LRN + f"{k}/{f}.jsonl").splitlines() if x.strip()]  # noqa: E731
    if d <= "2027-01-01":                 # the pre-launch period of 26 to 31 December, asked for by AP; it never counts as proof
        want = [("btc", (D + DAY).isoformat())] * (d <= "2026-12-30") + [("gold", d)] * (D.weekday() < 5 and d <= "2026-12-30")
        yield "FWD-LEARN pre-launch", ", ".join(x for x in (miss(want, {(r["asset"], r["for"]) for r in learn("sizes", "early")}),
                                                           miss([y] if d >= "2026-12-28" else [], {r["day"] for r in learn("daily", "early")})) if x)
    if d >= "2026-12-31":                 # run at 06:46 UTC: tomorrow's Bitcoin size, and on every weekday today's gold size
        yield "FWD-LEARN sizes", miss([("btc", (D + DAY).isoformat())] + [("gold", d)] * (D.weekday() < 5), {(r["asset"], r["for"]) for r in learn("sizes")})
    if d >= "2027-01-01":
        R, s = learn("forecasts"), Y - DAY
        while not traded(s):              # a gold close can reach the free source a day late
            s -= DAY
        old = s.isoformat() >= "2027-01-01" and not any(r["asset"] == "gold" and r["made_at"] >= s.isoformat() for r in R)
        yield "FWD-LEARN forecasts", miss([("btc", d)], {(r["asset"], r["made_at"]) for r in R}) + (f" gold: none since {s}" if old else "")
    if d >= "2027-01-05":
        yield "FWD-LEARN finished days", "" if any(r["day"] >= (D - 3 * DAY).isoformat() for r in learn("daily")) else f"no row since {D - 3 * DAY}"
    marks = [r["moment"] for r in rows("xkvkx8", ALARM + "log/checks.csv") if "T" in r["moment"]]      # runs at 00:31 and 12:31 UTC
    old = (now - dt.timedelta(hours=30)).strftime("%Y-%m-%dT%H:%M")
    yield "Price alarm", "" if marks and max(marks) >= old else f"no price checked since {max(marks) if marks else 'the start'}"
    J = [json.loads(x) for f in files("vfmj4x", JOB + "log/summary")[-2:] for x in show("vfmj4x", f).splitlines() if x.strip()]
    if J or d >= "2027-01-02":            # record job at 00:35, 04:35 ... UTC; a summary arrives within 80 minutes. Checked from its first run on
        have, slots = {x["job"][:11] + f"{int(x['job'][11:13]) // 4 * 4:02d}" for x in J}, []
        t = now.replace(hour=now.hour // 4 * 4, minute=35, second=0, microsecond=0)
        while t > now - dt.timedelta(hours=26):
            if t + dt.timedelta(minutes=80) <= now and (not J or t.strftime("%Y-%m-%dT%H:%M:%SZ") >= J[0]["job"][:16]):
                slots.append(t.strftime("%Y-%m-%dT%H"))
            t -= dt.timedelta(hours=4)
        yield "Record job: runs", miss(slots[::-1], have)
        late = [x["job"] for x in J if x["job"] >= (now - DAY).isoformat() and x["steps"].get("bids", {}).get("window") and not x["steps"]["bids"].get("before_start")]
        yield "Record job: bids committed before their hour", ", ".join(late)
        for step in ("bids", "crash", "thin"):
            o = next((x["steps"][step] for x in reversed(J) if step in x["steps"]), None)
            if o:
                yield f"Record job: {step}", "" if o["ok"] or o["in_a_row"] < 2 else f"failed {o['in_a_row']} times in a row"
    J = [json.loads(x) for m_ in {y[:7]} for x in show("5zn00n", f"research/eight/forward/{m_}.jsonl").splitlines() if x.strip()]
    yield "Collection: exchange flows and order book", miss([y], {j["fetched"][:10] for j in J})
    if D.weekday() in (1, 2, 3, 4, 5) and d >= "2026-12-25":
        try:
            have = {json.loads(x)["fetched"][:10] for x in open(f"{FUNDS}{d[:7]}.jsonl")}
        except OSError:
            have = set()
        yield "Collection: fund sizes", miss([d], have)
    yield "Collection: options, 06:55", "" if files("x4xtlq", f"research/hybrid/options/forward/{d}") else d
    A = " ".join(files("egg5ej", f"research/hybrid/anticipation/forward/{y}") + files("egg5ej", f"research/hybrid/anticipation/forward/{d}"))
    yield "Collection: Deribit and Kalshi, twice a day", ", ".join(f"{s} {x} {h}h" for s in ("deribit", "kalshi") for x, h in ((y, "12"), (d, "00"), (d, "12"))
                                                                   if not re.search(rf"/{x}/{s}_{h}\d\dZ", A))
    if traded(Y) and y not in EARLY:
        yield "Collection: gold options", "" if any(f"gld_{y}" in f for f in files("mqm673", "research/volopt/forward")) else y
    if y <= "2027-01-31":
        yield "Collection: gold news speed", "" if any(f"/runs/{y.replace('-', '')}T" in f for f in files("tjn2iv", "research/hybrid/latency/forward/runs")) else y
    W = {f.split("/work/")[1][:8] for f in files("gk1a1j", "research/v2/reader/r2/shadow/work") if "/work/" in f}
    yield "News reader (no run saved for 3 days)", "" if any((D - k * DAY).strftime("%Y%m%d") in W for k in range(4)) else "no run"
    if d >= "2026-12-25":
        p = os.path.join(ROOT, f"research/collect/spreads/{d[:7]}_runs.csv")
        R = {(r["date"], r["exchange"]) for r in csv.DictReader(open(p)) if r["rows"] != "0"} if os.path.exists(p) else set()
        yield "Collection: real spreads", miss([(d, "kucoin"), (d, "hyperliquid")], R)
    age = (now - dt.datetime.fromisoformat(git("log", "-1", "--format=%cI", ref("main")).strip())).total_seconds() / 60
    yield "Live MINT", "" if age < 60 else f"no save for {age:.0f} minutes"


def blobs():
    return {b: {p: (git("ls-tree", ref(b), p).split() or [None] * 3)[2] for p in L} for b, L in RULES.items()}


def cmd_freeze():
    fetch()
    now = blobs()
    gone = [f"{b}:{p}" for b, L in now.items() for p, h in L.items() if not h]
    if gone:
        raise SystemExit(f"FAILED: not found {gone}")
    json.dump(dict(taken=dt.datetime.now(UTC).isoformat(timespec="seconds"), files=now), open(FP, "w"), indent=1)
    print("fingerprints taken:", sum(map(len, now.values())), "files")


def cmd_run():
    now = dt.datetime.now(UTC)
    out = [("Reading the branches", x) for x in fetch()]
    for name, bad in checks(now):
        out.append((name, bad))
    was = json.load(open(FP))["files"]
    ch = [f"{b}:{p}" for b, L in blobs().items() for p, h in L.items() if was[b].get(p) != h]
    out.append(("Rule files", "changed: " + ", ".join(ch) if ch else ""))
    seen = json.load(open(SEEN)) if os.path.exists(SEEN) else {}
    alt = []
    grown = {(b, f) for b, folder in GROW_DIRS for f in files(b, folder) + [k.split(":", 1)[1] for k in seen if k.startswith(f"{b}:{folder}/")]}      # a file seen before must still be there
    for b, p in GROW_ONLY + sorted(grown):
        x, k = show(b, p).encode(), f"{b}:{p}"
        if k in seen and hashlib.sha256(x[:seen[k]["bytes"]]).hexdigest() != seen[k]["sha256"]:
            alt.append(k)                 # keep the old mark, so that the problem stays visible
        else:
            seen[k] = dict(bytes=len(x), sha256=hashlib.sha256(x).hexdigest())
    out.append(("Logged rows", "altered: " + ", ".join(alt) if alt else ""))
    json.dump(seen, open(SEEN, "w"), indent=1)
    old = list(csv.DictReader(open(LOG))) if os.path.exists(LOG) else []
    exact = ("Rule files", "Logged rows")  # elsewhere a test that stays broken is reported once, until it has been well for 3 days
    recent = [r for r in old if r["problem"] and r["date"] >= (now.date() - (14 if r["check"] in exact else 3) * DAY).isoformat()]
    told = {(r["check"], r["problem"] if r["check"] in exact else "") for r in recent}
    is_new = lambda a, b: (a, b if a in exact else "") not in told  # noqa: E731
    with open(LOG, "a", newline="") as f:
        w = csv.writer(f)
        if not old:
            w.writerow(["date", "run_at", "check", "problem"])
        w.writerows([now.date().isoformat(), now.isoformat(timespec="seconds"), a, b] for a, b in out)
    bad = [(a, b) for a, b in out if b]
    for a, b in bad:
        print("NEW " if is_new(a, b) else "OLD ", a, "|", b)
    print(f"{len(out)} checks, {len(bad)} problems, {sum(is_new(a, b) for a, b in bad)} new")


if __name__ == "__main__":
    {"run": cmd_run, "freeze": cmd_freeze}[sys.argv[1] if len(sys.argv) > 1 else "run"]()
