from plant import *
S = "2027-01-10"

def test_clean_run_is_complete_and_passes_the_outside_check(base):
    w = base.w; assert not [x for x in w.said if x[2] != "ok"], [x for x in w.said if x[2] != "ok"][:2]
    assert w.rows("ref")[-1]["day"] == w.rows("mix")[-1]["day"] == "2027-02-04" and not w.notes("ref", "refined") and not w.notes("mix", "CORE")
    assert w.outside(at(2027, 2, 5, 19)) == []                         # frozen programs copied byte for byte: their real fingerprints match

def test_T01_one_missed_run_of_the_daily_jobs_is_caught_up(case):
    w = case(S, "2027-01-14", ups=False, skip=lambda k, t: k in ("ref", "mix") and t.day == 12)
    assert case.off(w, "ref", "refined") == case.off(w, "mix", "CORE") == 0 and case.last(w, "ref") == case.last(w, "mix") == "2027-01-13"

def test_T01_a_missed_upstream_run_is_marked_when_gold_was_due(case):
    w = case(S, "2027-01-14", skip=lambda k, t: k in ("v1", "l2") and t.hour == 6 and t.day == 12); assert "2027-01-12" in w.notes("ref", "refined") and "2027-01-12" in w.notes("mix", "CORE")

@present("M2")
def test_T01_a_missed_bitcoin_decision_is_marked_in_the_two_judged_records(case):
    """FWD-V1 itself counts such a day as missing; its daily row carries no mark, so REF and MIX take the day as whole"""
    w = case(S, "2027-01-14", skip=lambda k, t: k == "v1" and t.hour == 12 and t.day == 12); st = json.load(open(f"{w.dir}/{V1}/v14/status.json")); assert st["missing_days"] == ["2027-01-12"]
    assert "2027-01-12" in w.notes("ref", "refined") and "2027-01-12" in w.notes("mix", "CORE without SHRIX")

def test_T02_run_twice_changes_nothing(case):
    w = case(S, "2027-01-12"); a = [w.rows(k) for k in ("ref", "mix", "v1", "l2", "v1d", "l2d")]
    for k in ("v1", "l2", "mix", "ref"): assert w.run(k, at(2027, 1, 12, 12, 58))[0] == "ok"
    assert a == [w.rows(k) for k in ("ref", "mix", "v1", "l2", "v1d", "l2d")]

def test_T03_two_runs_at_once(case):
    """REF has a lock. The tasks run in separate clones, so the second push of the others meets a conflict and is refused, never merged into one file"""
    import fcntl
    w = case(S, "2027-01-11", ups=False); l = open(f"{w.dir}/{REF}/log/.lock", "w"); fcntl.flock(l, fcntl.LOCK_EX); n = len(w.rows("ref")); e, o = w.run("ref", at(2027, 1, 12, 12, 55)); assert "ANOTHER RUN" in o and len(w.rows("ref")) == n; l.close()
    d = tempfile.mkdtemp(dir=os.environ["MINT_SCRATCH"]); g = lambda c, *a: subprocess.run(["git", "-C", f"{d}/{c}", "-c", "user.name=x", "-c", "user.email=x@x", "-c", "commit.gpgsign=false", *a], capture_output=True, text=True)
    os.makedirs(f"{d}/o"); g("o", "init", "-q", "--bare", "-b", "m"); subprocess.run(["git", "clone", "-q", f"{d}/o", f"{d}/a"], capture_output=True); g("a", "checkout", "-q", "-b", "m"); open(f"{d}/a/log", "w").write("day 1 seen 1\nday 2 seen 1\n"); g("a", "add", "log"); g("a", "commit", "-qm", "0"); assert g("a", "push", "-q", "origin", "m").returncode == 0
    subprocess.run(["git", "clone", "-q", "-b", "m", f"{d}/o", f"{d}/b"], capture_output=True)
    for c, s in (("a", "4"), ("b", "5")): open(f"{d}/{c}/log", "a").write(f"day 3 seen {s}\n"); g(c, "commit", "-qam", c)
    assert g("a", "push", "-q", "origin", "m").returncode == 0 and g("b", "push", "-q", "origin", "HEAD:m").returncode != 0; g("b", "fetch", "-q", "origin", "m"); assert g("b", "merge", "-q", "--no-edit", "FETCH_HEAD").returncode != 0
    assert g("b", "push", "-q", "origin", "HEAD:m").returncode != 0 and g("b", "diff", "--quiet", "HEAD", "FETCH_HEAD", "--", "log").returncode != 0      # so SAVED / PUSHED is not printed and the task says so

def test_T04_T05_a_late_run_logs_no_decision(case):
    w = case(S, "2027-01-11", refs=False, mixs=False)
    for t in (at(2027, 1, 12, 1, 1), at(2027, 1, 12, 5, 59)): n = len(w.rows("v1d")); e, o = w.run("v1", t); assert "MISSED" in o and len(w.rows("v1d")) == n
    e, o = w.run("v1", at(2027, 1, 12, 6, 0)); assert e == "ok" and any(r["decision_utc"].startswith("2027-01-12T06") for r in w.rows("v1d"))

@pytest.mark.parametrize("days", [3, 10])
def test_T13_T14_no_run_at_all_for_days(case, days):
    a = at(2027, 1, 11); b = a + days * DAY; w = case(S, str((b + 2 * DAY).date()), skip=lambda k, t: a <= t < b, outside=True)
    assert len(w.notes("ref", "refined")) == days == len(w.notes("mix", "CORE")) and case.last(w, "ref") == str((b + DAY).date()); assert any("FWD-V1" in x for x in w.alarm) and abs(case.off(w, "ref", "refined")) < .05

def test_T15_daily_jobs_dead_for_a_month_then_one_run(case):
    w = case("2027-01-02", "2027-02-04", ups=False, skip=lambda k, t: t < at(2027, 2, 4)); assert case.off(w, "ref", "refined") == case.off(w, "mix", "CORE without SHRIX") == case.off(w, "mix", "GROWTH") == 0 and case.last(w, "ref") == "2027-02-03"

def test_T09_first_day_is_a_holiday(base):
    w = base.w; R = [r for r in w.rows("ref") if r["day"] == "2027-01-01"]; M = [r for r in w.rows("mix") if r["day"] == "2027-01-01"]; assert len(R) == 2 and len(M) == 7
    first = [x for x in w.said if x[1] in ("ref", "mix") and x[0].startswith("2027-01-0")]; assert all(x[2] == "ok" for x in first) and "not started" in first[0][3] and "NOTHING TO DO" in first[1][3]

def test_T06_T07_T09_T10_calendars(base):
    w = base.w; F, M = w.program("ref"), w.program("mix"); D = [T.date(2027, 1, 1) + i * DAY for i in range(1096)]
    H = "2027-01-01 2027-01-18 2027-02-15 2027-03-26 2027-05-31 2027-06-18 2027-07-05 2027-09-06 2027-11-25 2027-12-24 2028-01-17 2028-02-21 2028-04-14 2028-05-29 2028-06-19 2028-07-04 2028-09-04 2028-11-23 2028-12-25 2029-01-01 2029-01-15 2029-02-19 2029-03-30 2029-05-28 2029-06-19 2029-07-04 2029-09-03 2029-11-22 2029-12-25".split()
    assert [str(d) for d in D if d.weekday() < 5 and not F.nyse(d)] == H and all(F.nyse(d) == M.nyse(d) for d in D)
    C = w.program("check"); assert {h for h in H if h[:4] == "2027"} <= C.CLOSED      # the outside check's own list ends on 1 January 2028
    rows = [dict(day=str(d), book="refined", **{"return": "0.001"}, best_mint="0.0005") for d in D if d != T.date(2028, 5, 9)]; m = [x for x, _ in F.months(rows)]; assert len(m) == 35 and "2028-02" in m and "2028-05" not in m and "2027-12" in m      # 29 February counted, an incomplete month never judged
    assert len(F.months([r for r in rows if r["day"] <= "2028-02-28"])) == 13 and F.arrival(T.date(2027, 12, 23)) == T.date(2027, 12, 27) and M.half(T.date(2027, 11, 26)) and not M.half(T.date(2027, 12, 24))

def test_T08_new_york_clock_change(base):
    F, M = (base.w.program(k) for k in ("ref", "mix")); K = M.Known(); Clock.t = at(2027, 3, 16, 12); M.from_coinbase(K, Clock.now())
    for d, h in (("2027-03-12", 20), ("2027-03-14", 19), ("2027-03-15", 19)): assert abs(K.num("ny", d, "15") / coin(at(2027, 3, int(d[8:]), h)) - 1) < 1e-9
    Clock.t = at(2027, 11, 9, 12); assert "2027-11-05" in F.yahoo("GLDM") and "2027-11-08" in F.yahoo("GLDM") and "2027-11-07" not in F.yahoo("GLDM")

@present("M12", repaired=False)
def test_T11_clock_six_hours_ahead_is_refused(case):
    """an unfinished six-hour candle then passes as the price of a mark that has not come yet"""
    w = case(S, "2027-01-11", plant=lambda w: setattr(w, "shift", H6), refs=False, mixs=False); assert not any(when_(r) >= at(2027, 1, 11, 18) for r in w.rows("v1d"))      # the last run was at 12:04 true time
def when_(r): return T.datetime.fromisoformat(r["decision_utc"].replace("Z", "+00:00"))

def test_T11_T12_clock_days_wrong(case):
    w = case(S, "2027-01-12", plant=lambda w: setattr(w, "shift", 2 * DAY)); assert case.off(w, "ref", "refined") == case.off(w, "mix", "CORE") == 0 and w.heard("v1", "CRASH")
    w = case(S, "2027-01-12", plant=lambda w: setattr(w, "shift", -2 * DAY)); assert case.off(w, "ref", "refined") == case.off(w, "mix", "CORE") == 0 and w.heard("v1", "STOP")
