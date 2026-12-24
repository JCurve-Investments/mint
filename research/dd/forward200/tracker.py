"""Forward tracking and stopping rules for MINT candidates (FORWARD_FRAMEWORK.md). Nothing here trades or places orders.

  tracker.py init <dir> <config.json>     write empty logs and freeze the config
  tracker.py decide <dir> <row.json>      append one decision; refuses late, early or altered records
  tracker.py day <dir> <row.json>         append one day's results
  tracker.py verify <dir>                 recheck the whole chain
  tracker.py evaluate <dir>               statuses under the stopping rules
  tracker.py selftest                     checks on made-up logs
"""
import csv, datetime as dt, hashlib, json, math, os, sys, tempfile
import numpy as np

GENESIS = "0" * 16
DECISION = ["decision_utc", "logged_utc", "model", "book", "rules_hash", "newest_input_utc", "inputs_hash", "signal", "step", "price", "implied_vol", "entry_price", "add_1", "add_2", "stop", "target_weight", "held_weight", "volatility", "book_equity", "book_peak", "cost_modelled", "cost_actual", "action", "reason", "news_published_utc", "news_seen_utc", "quote", "fill_price", "fees", "note", "prev", "hash"]
DAILY = ["day", "champion", "candidate", "cash", "cost_modelled", "cost_actual", "trades", "forecast_sd", "btc_move", "positions_differ", "carry_and_interest_gap", "void", "note", "prev", "hash"]
LATE_MIN, MIN_DAYS, MIN_DIFF, MAX_VOID = 60, 60, 20, .05
DEFAULT = dict(candidate="", champion="", rules_hash="", start="", max_days=365, alpha=.05, candidates=1, champion_share=1.0, stop_fall=.20, review_fall=.15, cost_limit=1.5, first_slot="", slots_per_day=1)


def digest(row, cols): return hashlib.sha256(json.dumps([str(row.get(c, "")) for c in cols if c != "hash"]).encode()).hexdigest()[:16]
def read(path):
    with open(path, newline="") as f: return list(csv.DictReader(f))
def when(s):
    t = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    if t.tzinfo is None: raise ValueError(f"time without a zone: {s}")
    return t


def config(d):
    c = json.load(open(f"{d}/config.json")); f = c.pop("frozen", None)
    if f != hashlib.sha256(json.dumps(c, sort_keys=True).encode()).hexdigest()[:16]: raise SystemExit("config changed after launch: test is invalid")
    return c


def init(d, c):
    if os.path.exists(f"{d}/config.json"): raise SystemExit("already launched")
    c = DEFAULT | c
    if not (c["candidate"] and c["champion"] and c["rules_hash"] and c["start"]): raise SystemExit("candidate, champion, rules_hash and start are required")
    os.makedirs(d, exist_ok=True); json.dump(c | dict(frozen=hashlib.sha256(json.dumps(c, sort_keys=True).encode()).hexdigest()[:16]), open(f"{d}/config.json", "w"), indent=1)
    for n, cols in (("decisions", DECISION), ("daily", DAILY)):
        with open(f"{d}/{n}.csv", "w", newline="") as f: csv.writer(f).writerow(cols)


def problems(row, c):
    """Reasons a decision can't count."""
    t, l, n = (when(row[k]) for k in ("decision_utc", "logged_utc", "newest_input_utc")); P = []
    if n > t: P.append("used an input newer than the decision")
    if l < t: P.append("logged before the decision time")
    if l > t + dt.timedelta(minutes=LATE_MIN): P.append(f"logged more than {LATE_MIN} minutes late")
    if row["rules_hash"] != c["rules_hash"]: P.append("rules changed since launch")
    if t.date() < dt.date.fromisoformat(c["start"]): P.append("before the start date")
    return P


def append(path, row, cols):
    old = read(path); extra = set(row) - set(cols)
    if extra: raise SystemExit(f"unknown fields: {sorted(extra)}")
    row = {k: row.get(k, "") for k in cols}; row["prev"] = old[-1]["hash"] if old else GENESIS; row["hash"] = digest(row, cols)
    with open(path, "a", newline="") as f: csv.DictWriter(f, cols).writerow(row)


def decide(d, row):
    c = config(d); row = {"logged_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")} | row; P = problems(row, c)
    if P: raise SystemExit("refused: " + "; ".join(P))
    if any((o["decision_utc"], o["model"], o["book"]) == (row["decision_utc"], row["model"], str(row["book"])) for o in read(f"{d}/decisions.csv")): raise SystemExit("refused: already logged; a decision is never rewritten")
    append(f"{d}/decisions.csv", row, DECISION)


def day(d, row):
    c = config(d); old = read(f"{d}/daily.csv"); t = dt.date.fromisoformat(row["day"])
    if t < dt.date.fromisoformat(c["start"]) or t >= dt.datetime.now(dt.timezone.utc).date(): raise SystemExit("refused: day is before the start or not finished")
    if old and t <= dt.date.fromisoformat(old[-1]["day"]): raise SystemExit("refused: days are added once, in order")
    append(f"{d}/daily.csv", row, DAILY)


def verify(d):
    """Every problem found in the logs; empty when clean."""
    c = config(d); P = []
    for n, cols in (("decisions", DECISION), ("daily", DAILY)):
        prev = GENESIS
        for i, r in enumerate(read(f"{d}/{n}.csv"), 2):
            if r["prev"] != prev or r["hash"] != digest(r, cols): P.append(f"{n}.csv line {i}: altered, removed or reordered"); break
            prev = r["hash"]
            if n == "decisions": P += [f"decisions.csv line {i}: {x}" for x in problems(r, c)]
    return P


def confidence(x, alpha, n_star=365):
    """Two-sided sequence for the mean that may be read every day (Waudby-Smith et al. 2021), as in FWD-BRK's monitor."""
    n = len(x); m, s = float(np.mean(x)), float(np.std(x, ddof=1)); r = (-2 * math.log(alpha) + math.log(-2 * math.log(alpha) + 1)) / n_star
    h = s * math.sqrt(2 * (n * r + 1) / (n * n * r) * math.log(math.sqrt(n * r + 1) / alpha)); return m - h, m + h


def fall(x): e = np.r_[1, np.cumprod(1 + np.asarray(x, float))]; return float((1 - e / np.maximum.accumulate(e)).max())


def judge(champion, candidate, cash, c, missing=0, differ=None):
    """Status from the days so far. missing = days void, absent or with a decision missed since the start. differ = days on which the two held different positions."""
    a, b, i = (np.asarray(v, float) for v in (champion, candidate, cash)); n = len(b); x = b - c["champion_share"] * a - (1 - c["champion_share"]) * i; dd = fall(b) if n else 0.; R = dict(days=n, missing=missing, candidate_fall=round(100 * dd, 1))
    if dd >= c["stop_fall"]: return R | dict(status="STOP: loss limit reached")
    if missing > max(3, MAX_VOID * n): return R | dict(status="INVALID: too many missing days")
    if n < MIN_DAYS or ((np.abs(x) > 1e-12).sum() if differ is None else differ) < MIN_DIFF: return R | dict(status="OPEN: too early to judge")
    lo, hi = confidence(x, c["alpha"] / c["candidates"]); top = np.sort(x)[::-1]
    R |= dict(gain_per_year=round(36500 * float(x.mean()), 1), low=round(36500 * lo, 1), high=round(36500 * hi, 1), gain_without_best_3_days=round(36500 * float(top[3:].mean()), 1), review=dd >= c["review_fall"])
    if lo > 0: s = "PASS" if R["gain_without_best_3_days"] > 0 else "OPEN: gain rests on three days"
    elif hi < 0: s = "STOP: worse than the champion"
    else: s = "NOT PROVEN: time is up" if n >= c["max_days"] else "OPEN"
    return R | dict(status=s)


def ranges(sd, move, p=.90):
    """Share of days inside the forecast 90% range, and an exact two-sided test."""
    from scipy.stats import binomtest
    sd, move = np.asarray(sd, float), np.asarray(move, float); k = int((np.abs(move) <= 1.645 * sd).sum()); return dict(days=len(sd), inside_pct=round(100 * k / len(sd), 1), p=round(float(binomtest(k, len(sd), p).pvalue), 4))


def evaluate(d):
    P = verify(d); c = config(d); D = read(f"{d}/daily.csv")
    if P: return dict(status="INVALID: records don't check out", problems=P)
    if not D: return dict(status="OPEN: no finished day yet", decisions=len(read(f"{d}/decisions.csv")))
    start, last = dt.date.fromisoformat(D[0]["day"]), dt.date.fromisoformat(D[-1]["day"]); first = when(c["first_slot"]) if c["first_slot"] else None; seen = {}
    for r in read(f"{d}/decisions.csv"): t = when(r["decision_utc"]); seen.setdefault(t.date(), set()).add(t)
    def whole(x):
        slots = [dt.datetime(x.year, x.month, x.day, tzinfo=dt.timezone.utc) + dt.timedelta(hours=24 * i / c["slots_per_day"]) for i in range(c["slots_per_day"])]; return all(t in seen.get(x, ()) for t in slots if first is None or t >= first)
    void = {r["day"] for r in D if r["void"] in ("1", "True", "true")}; days = {r["day"] for r in D}; span = [start + dt.timedelta(days=i) for i in range((last - start).days + 1)]; missing = [str(x) for x in span if str(x) not in days or str(x) in void or (first and not whole(x))]
    # a bad day still counts in the profit and the fall: dropping it could hide a loss
    good = D; col = lambda k: [float(r[k]) for r in good]; R = judge(col("champion"), col("candidate"), col("cash"), c, len(missing), sum(r["positions_differ"] == "1" for r in D) if any(r["positions_differ"] for r in D) else None); R["missing_days"] = missing; R["total_pct"] = {k: round(100 * float(np.prod(1 + np.array(col(k))) - 1), 2) for k in ("candidate", "champion", "cash")}
    f = [r for r in good if r["forecast_sd"] and r["btc_move"]]
    if len(f) >= 60: R["ranges"] = ranges([r["forecast_sd"] for r in f], [r["btc_move"] for r in f])
    k = [r for r in good if r["cost_actual"] and float(r["trades"] or 0)]; m = sum(float(r["cost_modelled"]) for r in k)
    if sum(float(r["trades"]) for r in k) >= 30 and m > 0: q = sum(float(r["cost_actual"]) for r in k) / m; R["cost_ratio"] = round(q, 2); R["cost_ok"] = q <= c["cost_limit"]
    return R


def selftest():
    d = tempfile.mkdtemp() + "/t"; init(d, dict(candidate="x", champion="v1", rules_hash="r", start="2026-01-01")); g = dict(decision_utc="2026-01-01T00:00:00Z", logged_utc="2026-01-01T00:05:00Z", newest_input_utc="2026-01-01T00:00:00Z", model="x", book=0, rules_hash="r", target_weight=.1)
    def refused(f, *a):
        try: f(*a)
        except SystemExit: return True
        return False
    decide(d, g); assert refused(decide, d, g)
    for k in (dict(newest_input_utc="2026-01-01T00:00:01Z"), dict(logged_utc="2026-01-01T01:01:00Z"), dict(logged_utc="2025-12-31T23:59:00Z"), dict(rules_hash="q"), dict(decision_utc="2025-12-31T00:00:00Z")): assert refused(decide, d, g | dict(book=1) | k), k
    for j in range(80): day(d, dict(day=str(dt.date(2026, 1, 1) + dt.timedelta(days=j)), champion=.0, candidate=.01 + .001 * (j % 3), cash=0))
    assert refused(day, d, dict(day="2026-01-05", champion=0, candidate=0, cash=0)) and verify(d) == [] and evaluate(d)["status"] == "PASS"
    t = open(f"{d}/daily.csv").read(); open(f"{d}/daily.csv", "w").write(t.replace("0.011", "0.111", 1)); assert evaluate(d)["status"].startswith("INVALID")
    L = t.splitlines(True); open(f"{d}/daily.csv", "w").write("".join(L[:40] + L[41:])); assert verify(d); open(f"{d}/daily.csv", "w").write(t); c = json.load(open(f"{d}/config.json")); json.dump(c | dict(alpha=.5), open(f"{d}/config.json", "w")); assert refused(evaluate, d)
    c = dict(DEFAULT); z = np.zeros(100); r = np.random.default_rng(0).normal(0, .01, 100); assert judge(z, np.r_[-.21, z[1:]], z, c)["status"].startswith("STOP: loss") and judge(z, -.01 - abs(r) / 9, z, c | dict(stop_fall=2))["status"].startswith("STOP: worse") and judge(z[:50], r[:50], z[:50], c)["status"].startswith("OPEN: too early")
    assert judge(z, r, z, c, 9)["status"].startswith("INVALID"); print("selftest ok")


if __name__ == "__main__":
    k, a = sys.argv[1], sys.argv[2:]
    if k == "init": init(a[0], json.load(open(a[1])))
    elif k in ("decide", "day"): globals()[k](a[0], json.load(open(a[1])))
    elif k == "verify": print(json.dumps(verify(a[0]), indent=1))
    elif k == "evaluate": print(json.dumps(evaluate(a[0]), indent=1))
    elif k == "selftest": selftest()
    else: raise SystemExit(__doc__)
