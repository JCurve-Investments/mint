#!/usr/bin/env python3
"""Second figure for three paper tests: trade at the first hourly price AFTER the decision was saved (approved by AP, 24 Dec 2026).

  python3 -B research/forward_checks/late_entry.py     # Mondays; writes log/late_entry.json

Hybrid, SH-1/SH-2 and the funding tests count returns from 00:00 UTC, although their decisions reach GitHub 6 to 13 hours
later. Their verdict rules keep that figure. This program works out both ways of counting on the same hourly prices, so that
the difference is the effect of the delay alone. The saving time is the commit time of each logged row, not the row's own claim.

  Positions (Hybrid and shadows, Bitcoin only): Kraken's hourly Bitcoin index; no-trade band .10, fee .05%, slippage .03% plus
    .02 of the normal daily move, as in their rules; funding is Kraken's hourly rate for Hybrid and 8% a year for the shadows.
    A row saved after a newer decision has replaced it is never traded in the second figure.
  Funding books: their own unchanged program, with each day running from one saving time to the next. Funding itself is still
    counted by calendar day, a small approximation.
  Gold is not recomputed: it fills at the New York close after the decision. Rows saved after 18:30 UTC of their day, when
    that close is set, are listed as late.
Kraken prices are used for all, so the first figure differs slightly from each test's official one. Descriptive only.
"""
import csv, datetime as dt, importlib.util, io, json, math, os, statistics as st, subprocess, sys, tempfile, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(HERE, "log", "late_entry.json")
UTC, DAY, HOUR = dt.timezone.utc, dt.timedelta(days=1), dt.timedelta(hours=1)
EVO, EE9 = "claude/project-thread-evowtm", "claude/project-thread-ee9zkn"
CAR = "research/hybrid/carry/"
KR = "https://futures.kraken.com"
FIRST = dt.datetime(2026, 12, 22, tzinfo=UTC)


def git(*a):
    return subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True, timeout=900, check=True).stdout


def logged(branch, path):
    """Rows of a log, each with the time at which the commit that added it was made."""
    try:
        txt = git("blame", "--line-porcelain", f"refs/remotes/origin/{branch}", "--", path)
    except subprocess.CalledProcessError:
        return []
    lines, when = [], []
    for x in txt.splitlines():
        if x.startswith("committer-time "):
            t = dt.datetime.fromtimestamp(int(x.split()[1]), UTC)
        elif x.startswith("\t"):
            lines.append(x[1:])
            when.append(t)
    R = list(csv.DictReader(io.StringIO("\n".join(lines))))
    assert len(R) == len(lines) - 1, "a logged row spans two lines"
    return [dict(r, saved=t) for r, t in zip(R, when[1:])]


def get(url):
    for k in range(4):
        try:
            return json.loads(urllib.request.urlopen(url, timeout=60).read())
        except Exception:  # noqa: BLE001
            if k == 3:
                raise
            time.sleep(3 * 2 ** k)


def candles(kind, now):
    """{hour: (open, high)} from 40 days before the first decision; completed hours, plus the open of the current one."""
    out, a = {}, FIRST - 40 * DAY
    while a < now:
        b = min(a + 30 * DAY, now)
        for c in get(f"{KR}/api/charts/v1/{kind}/PF_XBTUSD/1h?from={int(a.timestamp())}&to={int(b.timestamp())}")["candles"]:
            out[dt.datetime.fromtimestamp(c["time"] / 1000, UTC)] = (float(c["open"]), float(c["high"]))
        a = b
    return out


def next_hour(t):
    h = t.replace(minute=0, second=0, microsecond=0)
    return h if h == t else h + HOUR


def track(events, px, rate, end):
    """Hourly account from FIRST to `end`. events = [(time, decision day, weight)] in the order in which they take effect."""
    ev, w, eq, peak, fall, newest = sorted(events), 0.0, 1.0, 1.0, 0.0, None
    t = FIRST
    while t < end:
        while ev and ev[0][0] <= t:
            _, day, target = ev.pop(0)
            if newest and day < newest:
                continue
            newest = day
            if abs(target - w) > 0.1:
                m = t.replace(hour=0)
                c = [px[m - k * DAY][0] for k in range(21) if m - k * DAY in px]
                move = st.pstdev([math.log(a / b) for a, b in zip(c, c[1:])]) if len(c) > 10 else 0.03
                eq *= 1 - abs(target - w) * (0.0005 + 0.0003 + 0.02 * move)
                w = target
        if t in px and t + HOUR in px:
            eq *= 1 + w * (px[t + HOUR][0] / px[t][0] - 1) - w * rate.get(t + HOUR, 0.0)
        peak = max(peak, eq)
        fall = min(fall, eq / peak - 1)
        t += HOUR
    return dict(total_pct=round((eq - 1) * 100, 3), worst_fall_pct=round(fall * 100, 3))


def positions(R, name, weight, px, rate, end):
    out = {}
    for s in sorted({r[name] for r in R if r["asset"] == "btc"}):
        q = [(dt.datetime.fromisoformat(r["date"] + "T00:00:00+00:00"), r) for r in R if r["asset"] == "btc" and r[name] == s]
        a = track([(d, d, float(r[weight])) for d, r in q], px, rate, end)
        b = track([(max(d, next_hour(r["saved"])), d, float(r[weight])) for d, r in q], px, rate, end)
        out[s] = dict(from_midnight=a, after_saving=b, difference_pct=round(b["total_pct"] - a["total_pct"], 3), rows=len(q),
                      rows_filled_in_later=[r["date"] for _, r in q if r["backfilled"] == "1"],
                      typical_delay_hours=round(st.median([(r["saved"] - d).total_seconds() / 3600 for d, r in q]), 1))
    late = sorted({r["date"] for r in R if r["asset"] == "gold" and r["saved"] > dt.datetime.fromisoformat(r["date"] + "T18:30:00+00:00")})
    return dict(bitcoin=out, gold_rows_saved_after_the_close=late,
                gold_rows_filled_in_later=sorted({r["date"] for r in R if r["asset"] == "gold" and r["backfilled"] == "1"}))


def funding_books(folder, books, px, perp, first):
    """Replay a funding test with its own program: once on calendar days, once from saving time to saving time."""
    R = logged(EE9, f"{CAR}{folder}/log/decisions.csv")
    if not R:
        return "no decisions yet"
    tmp = tempfile.mkdtemp()
    for p in ("carry_fwd.py", "FWD_CARRY_PREREG.md"):
        open(f"{tmp}/{p}", "w").write(git("show", f"refs/remotes/origin/{EE9}:{CAR}forward/{p}"))
    spec = importlib.util.spec_from_file_location("carry_copy", f"{tmp}/carry_fwd.py")
    C = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(C)
    C.DATA = f"{tmp}/data"
    os.makedirs(C.DATA)
    for p in ("funding_1h.csv", "index_1d.csv", "perp_1d.csv", "irx_1d.csv"):
        open(f"{C.DATA}/{p}", "w").write(git("show", f"refs/remotes/origin/{EE9}:{CAR}{folder}/data/{p}"))
    fund, idx, per, irx = C.load_store()
    W = {r["date"]: float(r["w_hybf"]) for r in R}
    when = {dt.date.fromisoformat(r["date"]): max(next_hour(r["saved"]), dt.datetime.fromisoformat(r["date"] + "T00:00:00+00:00")) for r in R}
    days = sorted(when)
    for a, b in reversed(list(zip(days, days[1:]))):      # a row saved after a newer one never gets a trade of its own
        when[a] = min(when[a], when[b])
    usable = [d for d in days if when[d] in px and when[d] in perp]
    if len(usable) < 2:
        return "needs two saved decisions"
    last = usable[-1] - DAY                                # the last day whose end is known
    I, P = dict(idx), dict(per)
    for d in usable:
        prev = d - DAY
        top = [px[t][1] for t in px if prev in when and when[prev] <= t < when[d]]
        I[prev], P[prev] = (px[when[d]][0], max(top) if top else idx.get(prev, (0, 0))[1]), perp[when[d]][0]
    out = {}
    for label, i, p in (("from_midnight", idx, per), ("after_saving", I, P)):
        _, daily = C.simulate((fund, i, p, irx), W, first, last)
        for k in books:
            e, eq, pk, fall = [1 + r[f"{k}_ret"] for r in daily if r["date"] <= last.isoformat()], 1.0, 1.0, 0.0
            for x in e:
                eq *= x
                pk = max(pk, eq)
                fall = min(fall, eq / pk - 1)
            out.setdefault(k, {})[label] = dict(total_pct=round((eq - 1) * 100, 3), worst_fall_pct=round(fall * 100, 3), days=len(e))
    for k in books:
        out[k]["difference_pct"] = round(out[k]["after_saving"]["total_pct"] - out[k]["from_midnight"]["total_pct"], 3)
    return dict(books=out, rows_filled_in_later=[r["date"] for r in R if r["backfilled"] == "1"],
                typical_delay_hours=round(st.median([(r["saved"] - dt.datetime.fromisoformat(r["date"] + "T00:00:00+00:00")).total_seconds() / 3600 for r in R]), 1))


def selftest():
    px = {FIRST + k * HOUR: (100.0 * (1.01 if k >= 5 else 1.0), 101.0) for k in range(-24 * 25, 49)}
    end = FIRST + 48 * HOUR
    a = track([(FIRST, FIRST, 1.0)], px, {}, end)                      # in before the 1% jump at hour 5
    b = track([(FIRST + 9 * HOUR, FIRST, 1.0)], px, {}, end)           # in after it
    assert 0.85 < a["total_pct"] < 1 and -0.15 < b["total_pct"] < 0, (a, b)
    c = track([(FIRST + 30 * HOUR, FIRST, 1.0), (FIRST + 29 * HOUR, FIRST + DAY, 0.0)], px, {}, end)
    assert c["total_pct"] == 0, "a replaced row must not be traded"
    d = track([(FIRST, FIRST, 1.0)], {k: (100.0, 100.0) for k in px}, {t: 0.0001 for t in px}, end)
    assert abs(d["total_pct"] + 0.48 + 0.08) < 0.01, d                 # 48 hours of funding plus the cost of getting in
    print("selftest ok")


def main():
    now = dt.datetime.now(UTC)
    for b in (EVO, EE9):
        git("fetch", "-q", "--shallow-since=2026-12-20", "--filter=blob:none", "origin", f"+refs/heads/{b}:refs/remotes/origin/{b}")
    px, perp = candles("spot", now), candles("trade", now)
    end = now.replace(hour=0, minute=0, second=0, microsecond=0)
    real = {}
    for x in get(f"{KR}/derivatives/api/v4/historicalfundingrates?symbol=PF_XBTUSD")["rates"]:
        real[dt.datetime.fromisoformat(x["timestamp"].replace("Z", "+00:00"))] = float(x["relativeFundingRate"])
    fixed = {t: 0.08 / 8760 for t in px}
    H, S = logged(EVO, "research/hybrid/forward/log/journal.csv"), logged(EVO, "research/v3/shadow/log/decisions.csv")
    assert H and S, "a log could not be read"
    res = dict(as_of=now.isoformat(timespec="seconds"), counted_until=end.isoformat(), note="descriptive only, no verdict",
               FWD_HYB=positions(H, "model", "position", px, real, end), SHADOWS=positions(S, "strategy", "target_w", px, fixed, end),
               FWD_CARRY=funding_books("forward", ("C2B", "B0K"), px, perp, dt.date(2026, 12, 22)),
               FWD_ONEBOOK2=funding_books("forward2", ("ONEBOOK", "HYBK"), px, perp, dt.date(2026, 12, 25)))
    json.dump(res, open(OUT, "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    selftest() if sys.argv[1:] == ["selftest"] else main()
