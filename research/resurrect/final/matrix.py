"""Report 1. One verdict rule for every inventory row, then the resurrection matrix. The inventories are not edited. usage: matrix.py <folder for the spreadsheet>
Rule (PREREG.md, unchanged): "genuinely rejected" needs an error, the upper end of the 90% range below the smallest useful effect, and at least a 50% chance of having seen that effect. Same yardstick for the same unit: .013 for variance loss, 1 point for hit rate."""
import collections, json, os, re, sys
import openpyxl; from openpyxl.styles import Alignment, Font, PatternFill; from openpyxl.utils import get_column_letter
H = os.path.dirname(os.path.abspath(__file__)); A = f"{H}/../audit"; N = r"([-+]?\d*\.?\d+)"
R = [json.loads(l) | {"part": p} for p in ("before", "23dec") for l in open(f"{A}/inventory_{p}.jsonl")]
def read(r):
    t = r["power_note"] or ""; m = re.search(rf"90% range {N} to {N}", t); u = re.search(rf"useful {N}", t); c = re.search(r"(\d+)% chance of finding|finding a useful [-+\d.]+: (\d+)%", t)
    lo, hi = (float(m[1]), float(m[2])) if m else (None, None); u = float(u[1].rstrip(".")) if u else None; c = int(c[1] or c[2]) if c else None
    if u is not None and re.search("loss units|QLIKE|forecast-loss|score units", t): u = min(u, .013)
    if u is not None and "over base rate" in t: u = min(u, 1.)
    return lo, hi, u, c
NOTE = {"weak": "Leans no: the range lies below a useful gain, but the test had under a 50% chance of seeing one.", "none": "No error was ever reported, so it cannot be called rejected.", "wide": "The range still reaches a useful gain."}
for r in R:
    lo, hi, u, c = read(r); v = r["verdict"]; r["final"], r["note"] = v, ""
    if v == "genuinely rejected":
        k = "none" if hi is None or u is None else "wide" if hi >= u else "weak" if (c or 0) < 50 else None
        if k: r["final"], r["note"] = "inconclusive", NOTE[k]
    elif v == "inconclusive" and hi is not None and u is not None:
        if hi < u and (c or 0) >= 50: r["final"], r["note"] = "genuinely rejected", "The range lies below a useful gain and the test was strong enough to see one."
        elif hi < u: r["note"] = NOTE["weak"]
    r["power"] = f"{c}% chance of seeing a useful {u:g}" if c is not None and u is not None else (r["power_note"] or "Not known").split(". ")[0]
# what this audit did: ids -> (correction tried, made-up markets, real markets, money)
no = "Not simulated for this idea."
T = [("BIGWIN-BTC ALL-TOGETHER", "Reproduced exactly, then tested against equal average size, from 2019, on 2012-18, with the size cap kept and as a fixed core plus overlay.", no, "2021 to May 2025 +2.6 monthly. January 2019 to June 2025 -0.4 (error 2.4). Against equal average size -1.0 (2.3).", "-0.4 (2.4) points a year; core plus overlay -0.7 (1.6)"),
 ("BIGWIN BIGWIN-HOME REV1-SIZE REV2-SIZE U3-ML REV1-FEAT REV2-FEAT", "Nine other forecast targets on 17,299 trades: win, net result, big win, big loss, hold, wait, beat cash, win plus loss, best plus worst point.", no, "Extra link: win .013 (.013), big win -.001 (.013), hold .017 (.014). Big loss .094, which past return and volume explain.", "-0.4 to +0.6 points a year in a pooled book; none proven"),
 ("CLONE1 C5-VOL C5-COMBINED C5-DIPS CLONES-FOUR CLONES-THREE SIM1-LEARNER DEADCLUE HYB1-STACK TRANSFER-ADAPT C5-NEWS CLONE2S-TEN S2-CLUES", "New clone laboratory: four market generators, hidden clues, exam on generators the clones never saw.", "+1.34 (.08) points a year on 1,000 unseen worlds when clues are strong; -.14 (.01) when they are as weak as real ones.", "21 markets +.004 (p .18). No bet on 22 new markets, gold or Bitcoin.", "0"),
 ("TM-LEARN TM-RLS GOLD-LEARN V2-LEARN U3-LEARN REFIT MISTAKES LIVE-LEARNER TM-BANDIT HYB1-REGIME MI1-E-LEARN Q7-EXPERTS", "Eight learners compared with a frozen model on the same task, 2008 to 2025.", "Learning wins only when a clue is strong and changes.", "Forgetting minus frozen -.005 (.034) in link, p .55.", "Not shown"),
 ("NEWS1-BTC NEWS1-GOLD FRESH-NEWS STALE-NEWS HEADLINE-BALANCE WORD-MODEL TONE-BTC S2-ABSTAIN GATES C65 V2-NEWSWARN NEWS-SIZE S2-SIZE MAG-NEWS READER-VETO", "News used for risk instead of direction: nine news measures, a danger score for open positions, staying out on contradictory news.", no, "Falls over 5 days +0.27% better (0.49), p .29. Danger score link .018 (.034), p .30.", "Staying out: -6.6 to -9.6 points a year in the Bitcoin book"),
 ("V2-P2 HAKI-SIZE V2-VOL S4-VOLTGT MI1-D3 VV-LOG MI1-E-CONF MI1-E-REGIME WARNING-CUT SPIKE-CUT", "Faster volatility forecast, tested on nine coins it was not fitted on, for risk control and for profit. Perfect forecasts as a ceiling.", no, "Monthly risk miss .192 to .083 (p below .0001). Loss limits p .26.", "-3.7 to -5.1 points a year on those coins; +1.5 to +2.0 (4 to 5) with perfect forecasts"),
 ("VO-SELL VO-GOLDOPT DEAR-OPTIONS MI1-D1 MI1-D4 MI1-D2 VO-BUY", "Checked whether limited-risk option trades can be priced fairly with the free data.", no, "All four legs traded within an hour on only 17 to 18% of days, and there are no bid or ask prices.", "Cannot be measured"),
 ("FUND-DIPS INDEX-DIPS COIN-DIPS BTC-DIPS GOLD-DIPS V2-DIPS DIP-HEDGE", "Dip rule on 189 unused shares from 1990; larger bets when many markets fall together.", no, "Real before 2018, 0.0 (1.0) since. Shares falling together bounce more: +0.44% (.13).", "+0.4 (.5) points a year at equal risk; -0.6 (.9) since 2018; larger bets -0.43 (.11)"),
 ("FALSE-BREAKOUTS FILTER1-SHAPE", "Measured the most a false-breakout sorter could earn.", no, "The sorter mostly measures the size of the breakout day.", "At most 0.1% a trade"),
 ("ENGINE FUNDING-COINS FUNDING-PARK TM-CARRY CARRY-K1K4 CARRY-K5 MI1-D6 MI1-D5 VIX-ROLL COIN-MOMENTUM FUND-MOMENTUM GOLD-SILVER COIN-LOSERS Q3-VALUE Q8-CARRY MONTH-TURN V2-MONTHEND SHARES-BONDS BREADTH1 TREES-MONTHLY", "All 27 income streams joined under one fixed rule and added to MINT at 20% of risk.", no, "Alone Sharpe .79 (.29), .49 since 2018.", "+0.97 (1.45) points a year measured daily, about -0.2 to -0.4 weekly or monthly"),
 ("CARRY-K8", "Rebuilt from the raw data and compared with T-bills instead of idle cash.", no, "Reproduces at +9.0. Already inside MINT.", "0 extra; its funding now pays about 2.3% a year against 4.2% on T-bills"),
 ("ORDERS-PATIENT V2-ORDERS CARRY-K1K4 BRK-1700", "Patient orders on MINT's own 724 Bitcoin orders.", no, "94% fill inside 30 minutes; missed ones cost 0.29% each.", "+0.01 to +0.09 (.05) points a year"),
 ("WAIT-BTC WAIT-GOLD SCALE1-TIME SCALE1-PROOF SCALE2 SCALE3", "Forecast of whether to enter now or wait, on 17,299 trades.", no, "Extra link -.002 (.014), p .55.", "+0.16 (.13) points a year over waiting without a forecast")]
for r in R:
    d = next((t for t in T if r["id"] in t[0].split()), None)
    m = re.search(rf"{N} ?(points|%) a year", r["result"]); g = f"First study: {m[1]} {m[2]} a year" if m else "Not measured in money"
    sim = "First study: " + r["result"] if r["study"] in ("CLONE-1", "CLONE-5", "SIM-1") and not d else no
    r["cells"] = [r["id"], r["study"], r["family"], r["hypothesis"], r["original_reason"], r["root_cause"], d[1] if d else "Checked against its files; not run again. Best next try: " + (r["rescue"] or "none"), d[2] if d else sim, ("First study: " + r["result"] + (" This audit: " + d[3] if d else "")), (d[4] if d else g), r["power"], r["final"], r["note"]]
ids = {r["id"] for r in R}; bad = [i for t in T for i in t[0].split() if i not in ids]; assert not bad, bad
old, new = (collections.Counter(r[k] for r in R) for k in ("verdict", "final")); fam = collections.defaultdict(collections.Counter); [fam[r["family"]].update([r["final"]]) for r in R]
O = dict(rows=len(R), studies=len({r["study"] for r in R}), before_rule=old, final=new, changed=[[r["id"], r["verdict"], r["final"], r["note"]] for r in R if r["verdict"] != r["final"]], leans_no=sum("Leans no" in r["note"] for r in R), retested=sum(any(r["id"] in t[0].split() for t in T) for r in R), by_family=fam, rejected=[r["id"] for r in R if r["final"] == "genuinely rejected"], reason_checked=collections.Counter((r["reason_verified"] or "").split(",")[0].split(":")[0].split(" ")[0] for r in R))
json.dump(O, open(f"{H}/out/matrix.json", "w"), indent=1); print({k: v for k, v in O.items() if k not in ("changed", "rejected")}); print(len(O["changed"])); [print(c[0], "|", c[1], ">", c[2], "|", c[3][:12]) for c in O["changed"]]
W = openpyxl.Workbook(); fill = PatternFill("solid", fgColor="1F3A5F")
def sheet(ws, head, rows, wide):
    ws.append(head); [ws.append([("" if x is None else str(x) if not isinstance(x, (int, float)) else x) for x in q]) for q in rows]; ws.freeze_panes = "C2"; ws.auto_filter.ref = ws.dimensions
    for i, w in enumerate(wide, 1): ws.column_dimensions[get_column_letter(i)].width = w
    for q in ws.iter_rows():
        for c in q:
            c.alignment = Alignment(wrap_text=True, vertical="top"); c.data_type = "s" if isinstance(c.value, str) else c.data_type
            if c.row == 1: c.font, c.fill = Font(bold=True, color="FFFFFF"), fill
S = W.active; S.title = "Resurrection matrix"; sheet(S, ["Code", "Study", "Family", "Investigation", "Original verdict", "Verified root cause", "Correction attempted", "Synthetic result", "Real-market result", "Extra net profitability", "Statistical power", "Final verdict", "Note on the verdict"], [r["cells"] for r in R], [18, 20, 18, 38, 30, 42, 42, 32, 48, 32, 30, 22, 34])
K = ["id", "study", "family", "hypothesis", "mechanism", "data", "implementation", "pass_mark", "expected_effect", "result", "settings_tried", "independent_obs", "se", "power_note", "original_reason", "reason_verified", "still_justified", "root_cause", "rescue", "evidence_needed", "p", "source"]
sheet(W.create_sheet("Full inventory"), ["Code", "Study", "Family", "Original objective", "Economic mechanism", "Data used", "Implementation", "Pass requirements", "Expected effect", "Actual result", "Settings tried", "Independent observations", "Uncertainty", "Range and power", "Original reason for failure", "Reason checked", "Conclusion still justified", "Root cause", "Possible rescue", "Evidence needed", "p-value", "Source"], [[r[k] for k in K] for r in R], [18, 20, 18] + [34] * 19)
os.makedirs(sys.argv[1], exist_ok=True); W.save(f"{sys.argv[1]}/MINT_resurrection_matrix.xlsx")
