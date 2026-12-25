"""RESOLVE-153 spreadsheet. usage: sheet.py <out.xlsx>"""
import glob, json, os, sys
from collections import Counter
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, f"{H}/.."]; import res; b = res.b; from words import *
J = lambda p: json.load(open(f"{H}/../out/{p}")); V = J("verdicts.json"); C = J("combined.json"); R = V["rows"]; E = {}; A = {}
for f in glob.glob(f"{H}/../teams/*/entries/*.json"): e = json.load(open(f)); E[e["code"]] = e
for f in glob.glob(f"{H}/../teams/*/assignment.json"):
    for a in json.load(open(f)): A[a["code"]] = a
assert len(R) == 153 == len(E)
CL = {1: "1 Confirmed profitable", 2: "2 Promising, needs independent validation", 3: "3 Risk management only", 4: "4 Unprofitable under realistic conditions", 5: "5 Genuinely unresolved"}
D = lambda x: x if isinstance(x, dict) else {}
r2 = lambda x: None if x is None or isinstance(x, (str, dict, list)) or x != x else round(float(x), 2)
def side(x, own_inside=False):
    if isinstance(x, dict): return f"{x['gain']:+.2f} ({x['se']:.2f})" if x.get("gain") is not None and x.get("se") is not None else x.get("text") or "not measured separately"
    s = str(x or ""); return "Not applicable" if s.lower().startswith("not appl") and len(s) < 16 else s or "Not measured"
Q = []
for r in R:
    c = r["code"]; e = E[c]; o = D(e.get("own")); p = D(A[c]["p226_entry"].get("real")); g = lambda k: o.get(k) if o.get(k) is not None else p.get(k); n, s, x2 = r["gain"], r["se"], r["x2"]; est = ""
    traded = n is not None and s is not None and s > 1e-6; gr = r["gross"]
    if gr is None and traded and x2 is not None and x2 <= n and not r["inside"]: gr = 2 * n - x2; est = "worked out from the doubled-cost run"
    if c == "CARRY-K1K4": gr, est = None, "a cost saving; before costs there is no gain"
    w = g("window") or ["2015-07-20", "2025-06-30"]; yrs = max(.3, (res.pd.Timestamp(w[1]) - res.pd.Timestamp(w[0])).days / 365.25); bm = D(g("by_market")); m = D(C["marginal"].get(c))
    d = dict(r=r, e=e, c=c, traded=traded, net=n if traded else None, se=s if traded else None, gross=gr, est=est, bm=bm, sh0=g("sharpe_mint"), sh1=g("sharpe_new"), wf0=g("worst_fall_mint"), wf1=g("worst_fall_new"), m=m, yrs=yrs, p5=b.power(.5, s) if traded else None, p1=b.power(1., s) if traded else None, mde=res.smallest_seen(s) if traded else None, y1=res.years_needed(1., s, yrs) if traded else None)
    if r["inside"] and c in ("TM-BTC1M", "REV1-STATE"): d["sh1"] = d["wf1"] = None; d["bm"] = {}
    Q.append(d); c == "FUND-MOMENTUM" and print("years to show +1", d["y1"], d["mde"], "window", w, bm)
rank = sorted([d for d in Q if d["traded"] and not d["r"]["inside"]], key=lambda d: -d["r"]["shrunk_gain"])
for i, d in enumerate(rank, 1): d["rank"] = i
Q.sort(key=lambda d: (d["r"]["cls"], -(d["r"]["shrunk_gain"] if d["r"]["shrunk_gain"] is not None else -99)))
wb = Workbook(); F = "Arial"; HF = PatternFill("solid", fgColor="1F3A5F"); COL = {1: "C6E5C3", 2: "D9EFD5", 3: "D8E8F5", 4: "F3D3D0", 5: "F4F4F4"}; line = Border(bottom=Side(style="hair", color="BBBBBB"))
def title(ws, t, s):
    ws["A1"] = t; ws["A1"].font = Font(name=F, bold=True, size=14); ws["A2"] = s; ws["A2"].font = Font(name=F, size=10, italic=True); ws.sheet_view.showGridLines = False
def table(ws, top, head, rows, widths, cc=None, height=None):
    for j, h in enumerate(head, 1): k = ws.cell(top, j, h); k.font = Font(name=F, bold=True, color="FFFFFF", size=10); k.fill = HF; k.alignment = Alignment(wrap_text=True, vertical="center"); ws.column_dimensions[L(j)].width = widths[j - 1]
    ws.row_dimensions[top].height = 62
    for i, q in enumerate(rows, top + 1):
        for j, v in enumerate(q, 1):
            if isinstance(v, str) and v[:1] in "+-=" and not v.startswith("=COUNT"): pass
            k = ws.cell(i, j); k.value = v; k.font = Font(name=F, size=9); k.alignment = Alignment(wrap_text=True, vertical="top"); k.border = line
            if isinstance(v, str) and not v.startswith("=COUNT"): k.data_type = "s"
            if isinstance(v, float): k.number_format = "0.00" if any(w in head[j - 1] for w in ("Error", "reward for risk", "worst fall", "return %", "Smallest", "kept", "ears")) else "+0.00;-0.00;0.00"
            if j == cc and str(v)[:1].isdigit(): k.fill = PatternFill("solid", fgColor=COL[int(str(v)[0])])
        if height: ws.row_dimensions[i].height = height
S = wb.active; S.title = "Summary"; title(S, "The 153 inconclusive MINT ideas: summary", "24 December 2026. Paper research only. Data to 30 June 2025; the locked period was not used. MINT is unchanged.")
table(S, 4, ["Class", "Ideas", "What it means"], [[CL[k], f"=COUNTIF('All 153'!C5:C157,\"{CL[k]}\")", MEAN[k]] for k in CL] + [["Total", "=SUM(B5:B9)", ""]], [46, 10, 100], 1)
for i in range(5, 11): S.cell(i, 2).data_type = "f"
for i, t in enumerate(SUMMARY, 12): S.cell(i, 1, t).font = Font(name=F, size=10); S.merge_cells(start_row=i, start_column=1, end_row=i, end_column=3); S.cell(i, 1).alignment = Alignment(wrap_text=True, vertical="top"); S.row_dimensions[i].height = 32
def why(d): r = d["r"]; return " ".join(filter(None, [r["ruling"] or d["e"]["class_reason"], r["note"]]))
def comb(d):
    if d["r"]["inside"] and d["c"] != "TM-CARRY": return "Already inside MINT: 0 extra"
    m = d["m"]; return "Verified: 0. " + (f"Beside MINT since July 2020: {m['gain']:+.2f} ({m['se']:.2f}), link with MINT {m['link_with_mint']:+.2f}." + (f" Picked by the fair engine in {', '.join(map(str, m['picked']))}." if m.get("picked") else "") if m else "Nothing traded, so nothing to add.")
W = wb.create_sheet("All 153"); title(W, "Every investigation on one line", "Points = percentage points a year, after costs, at the same risk as today's best MINT. Number in brackets = error. For the two ideas already in MINT the figure is MINT with against without the idea.")
hd = ["Code", "Investigation", "Class", "Why this class", "Main reason it was inconclusive", "Did the idea or the test fail?", "Diagnosis", "Correction tried", "Result", "Extra profit a year, after costs (points)", "Error", "90% low", "90% high", "Before trading costs (points)", "At doubled costs (points)", "Bitcoin alone", "Gold alone", "In the combined MINT", "Evidence still missing", "Next step", "Rank", "Family"]
rows = [[d["c"], d["r"]["idea"], CL[d["r"]["cls"]], why(d), d["e"]["cause"].capitalize(), {"the idea": "The idea", "the testing method": "The testing method", "both": "Both", "neither, too little data": "Neither: too little data"}[d["e"]["fault"]], d["e"]["diagnosis"], d["e"]["correction"], ("After the audit: " + d["r"]["note"] + " Before it: " if d["c"] == "CARRY-K1K4" else "") + d["e"]["result"], r2(d["net"]) if d["traded"] else "Not measured", r2(d["se"]), r2(d["r"]["lo"]) if d["traded"] else None, r2(d["r"]["hi"]) if d["traded"] else None, r2(d["gross"]), r2(d["r"]["x2"]) if d["traded"] else None, side(d["e"]["btc"]), side(d["e"]["gold"]), comb(d), d["e"]["missing_evidence"], d["e"]["next_step"], d.get("rank", "In MINT" if d["r"]["inside"] else "n/a"), d["r"]["family"]] for d in Q]
table(W, 4, hd, rows, [18, 32, 20, 44, 20, 16, 40, 34, 60, 12, 8, 8, 8, 12, 12, 20, 20, 32, 40, 34, 8, 18], 3, 150); W.freeze_panes = "C5"; W.auto_filter.ref = f"A4:{L(len(hd))}{4 + len(rows)}"
N = wb.create_sheet("Risk and power"); title(N, "Reward for risk, falls, market conditions and statistical power", "Blank = not measured. Before-cost figures marked with a note are worked out from the doubled-cost run. Conditions: points a year earned in those months.")
hd = ["Code", "Class", "Extra a year (points)", "Error", "Before costs", "Note on 'before costs'", "Doubled costs", "MINT reward for risk", "New reward for risk", "MINT worst fall %", "New worst fall %", "Bull", "Bear", "Sideways", "Calm", "Stormy", "Chance it is truly positive (allows for luck)", "Cautious estimate (points)", "Chance of seeing a true +0.5", "Chance of seeing a true +1", "Smallest gain seen 8 times in 10", "Years of own history", "Years needed to show +1", "Source of the money figure"]
table(N, 4, hd, [[d["c"], CL[d["r"]["cls"]], r2(d["net"]), r2(d["se"]), r2(d["gross"]), d["est"] or None, r2(d["r"]["x2"]) if d["traded"] else None, r2(d["sh0"]), r2(d["sh1"]), r2(d["wf0"]), r2(d["wf1"])] + [r2(d["bm"].get(k)) for k in ("bull", "bear", "sideways", "calm", "stormy")] + [CH.get(d["c"], r2(d["r"]["chance"])), r2(d["r"]["shrunk_gain"]), r2(d["p5"]), r2(d["p1"]), r2(d["mde"]), round(d["yrs"], 1), None if d["y1"] is None else round(d["y1"], 1), d["r"]["source"]] for d in Q], [18, 24] + [10] * 3 + [18] + [10] * 17 + [24], 2); N.freeze_panes = "C5"; N.auto_filter.ref = f"A4:{L(len(hd))}157"
def pf(row): 
    for i in range(5, 158):
        for j in (17, 19, 20): N.cell(i, j).number_format = "0%"
pf(0)
T = wb.create_sheet("Tests and evidence"); title(T, "What exactly was tested, and on which new data", "Every test was written down before its result was computed. Items chosen after looking are named in the team reports.")
def ev(e):
    o = []
    for x in e.get("new_evidence") or []:
        if not isinstance(x, dict): continue
        k = next((q for q in ("sr", "link", "value", "gain", "net") if isinstance(x.get(q), (int, float)) and not isinstance(x.get(q), bool)), None)
        if k: o.append(f"{x.get('what', '')}: {x[k]:+.3f}" + (f" ({x['se']:.3f})" if isinstance(x.get("se"), (int, float)) else "") + {"sr": " reward for risk", "link": " link"}.get(k, " " + str(x.get("unit", ""))))
    return "; ".join(o) or "None"
table(T, 4, ["Code", "Investigation", "Team", "Methods used", "The test", "New data", "Results on new or other markets (error)", "Stand-in used", "Test on reserved data: p, then p after counting all such tests"], [[d["c"], d["r"]["idea"], TEAM[d["r"]["team"]], ", ".join(d["e"]["methods"]), d["e"]["test"], d["e"]["new_data"], ev(d["e"]), str(d["e"].get("stand_in") or "None"), None if d["r"].get("confirm_holm") is None or d["r"]["confirm_holm"] != d["r"]["confirm_holm"] else f"{float(d['r']['confirm_p']):.3f}; {d['r']['confirm_holm']:.2f}"] for d in Q], [18, 32, 20, 24, 50, 44, 60, 34, 20], None, 130); T.freeze_panes = "C5"
B = wb.create_sheet("Leaderboard"); title(B, "Possible profit improvements, ranked, small ones included", "Ranked by the cautious estimate, which pulls every result toward the average of all 153 according to its error. A high rank is not proof.")
table(B, 4, ["Rank", "Code", "Investigation", "Extra a year (points)", "Error", "Cautious estimate", "Chance truly positive", "Doubled costs", "Class", "Main doubt"], [[d["rank"], d["c"], d["r"]["idea"], r2(d["net"]), r2(d["se"]), r2(d["r"]["shrunk_gain"]), CH.get(d["c"], r2(d["r"]["chance"])), r2(d["r"]["x2"]), CL[d["r"]["cls"]], DOUBT.get(d["c"]) or why(d)] for d in rank], [7, 20, 46, 12, 8, 12, 12, 12, 26, 90], 9); B.freeze_panes = "C5"
for i in range(5, 5 + len(rank)): B.cell(i, 7).number_format = "0%"
X = wb.create_sheet("Current vs improved MINT"); title(X, "Current MINT against possible improved versions, at equal risk", "Returns are compound, after the costs charged in MINT's own record. They leave out small costs of up to about 1 point a year found by the profit audit, equally on both sides.")
h, k2, sm = C["honest"], C["class_2_together"], C["hindsight_same_rule"]; f = lambda o: [f"{o['window'][0]} to {o['window'][1]}", r2(o["eq_pp"]), r2(o["se"]), r2(o["lo"]), r2(o["hi"]), r2(o["return_mint"]), r2(o["return_new_equal_risk"]), r2(o["sharpe_mint"]), r2(o["sharpe_new"]), r2(o["worst_fall_mint"]), r2(o["fall_new_equal_risk"]), r2(o["kept_best_months"])]
table(X, 4, ["System", "Period", "Extra a year", "Error", "90% low", "90% high", "MINT return %", "New return %, same risk", "MINT reward for risk", "New reward for risk", "MINT worst fall %", "New worst fall %, same risk", "Best months kept %", "What it means"], [["Fair choice: each January from earlier years only (the headline)"] + f(h) + [FAIR], ["The same engine as first written, with a sizing fault"] + ["2019-01-01 to 2025-06-30", r2(C["as_first_written"]["eq_pp"]), r2(C["as_first_written"]["se"]), r2(C["as_first_written"]["lo"]), r2(C["as_first_written"]["hi"])] + [None] * 7 + ["The auditor found that an idea traded on one single day was taken for riskless and sized far too large. Shown for honesty, not to be quoted."], ["Copies of the ideas without any skill, same engine", "200 redraws", r2(C["no_skill_engine"]["average"]), r2(C["no_skill_engine"]["sd"])] + [None] * 9 + [f"{100 - 100 * C['no_skill_engine']['share_as_good']:.0f}% of the copies did as badly as the fair choice or worse."], ["The two promising ideas not yet in MINT, together: FUND-MOMENTUM and CARRY-K1K4"] + f(k2) + ["Chosen after seeing the results, so optimistic. The gain is well inside its error."], [f"All {sm['picked']} ideas with a positive past, chosen in hindsight", "2020-07-01 to 2025-06-30", r2(sm["gain"])] + [None] * 10 + [f"Not evidence: choosing the same way among copies without skill gives {sm['no_skill_average']:+.1f} on average."]], [50, 24] + [10] * 11 + [70])
K = wb.create_sheet("Changed conclusions"); chg = [d for d in Q if d["r"]["cls"] != 5]; title(K, f"{len(chg)} original conclusions changed", "All 153 started as 'inconclusive'. The other ideas stay unresolved, but most now have a tighter range or a named condition.")
table(K, 4, ["Code", "Investigation", "From", "To", "Project 226 (points, error)", "Now (points, error)", "Why it changed"], [[d["c"], d["r"]["idea"], "Inconclusive", CL[d["r"]["cls"]], f"{d['r']['p226_gain']:+.2f} ({d['r']['p226_se']:.2f})", f"{d['net']:+.2f} ({d['se']:.2f})" if d["traded"] else "n/a", why(d)] for d in chg], [20, 46, 14, 28, 16, 16, 100], 4)
Y = wb.create_sheet("Causes and methods"); title(Y, "Why the ideas were inconclusive, and what each method did", "Counts by idea. An idea can use several methods.")
cs = Counter(d["e"]["cause"] for d in Q); table(Y, 4, ["Main reason", "Ideas", "Of these now settled (classes 1 to 4)"], [[c.capitalize(), n, sum(d["e"]["cause"] == c and d["r"]["cls"] != 5 for d in Q)] for c, n in cs.most_common()], [40, 12, 60])
ms = Counter(m for d in Q for m in d["e"]["methods"]); t0 = 7 + len(cs); table(Y, t0, ["Method", "Ideas", "What it showed"], [[m, n, METH[m]] for m, n in ms.most_common()], [40, 12, 110])
Z = wb.create_sheet("Roadmap"); title(Z, "What would settle the remaining ideas", "Nothing here has started. Each new paper test needs AP's approval. The next step of every single idea is on the 'All 153' sheet."); table(Z, 4, ["Order", "Ideas", "Question", "What would settle it", "How long", "Size of the prize (points a year)"], [list(q) for q in ROAD], [8, 40, 50, 60, 26, 30])
U = wb.create_sheet("Audit and limits"); title(U, "What the Devil's Advocate changed, and what to keep in mind", "Two independent reviewers who built none of the tests."); table(U, 4, ["Kind", "What"], [list(q) for q in AUDIT], [24, 150])
for ws in wb: ws.page_setup.orientation = "landscape"; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True
wb.save(sys.argv[1]); print("saved", len(Q), Counter(d["r"]["cls"] for d in Q), len(chg), cs, ms); print([(d["rank"], d["c"], r2(d["net"]), r2(d["se"]), r2(d["r"]["shrunk_gain"]), r2(d["r"]["chance"]), d["r"]["cls"]) for d in rank[:22]]); print({k: C["honest"][k] for k in ("eq_pp", "se", "return_mint", "return_new_equal_risk")}, {k: k2[k] for k in ("eq_pp", "se", "lo", "hi", "return_mint", "return_new_equal_risk", "sharpe_mint", "sharpe_new", "worst_fall_mint", "fall_new_equal_risk", "kept_best_months")})
