"""Project 226 spreadsheet. usage: sheet.py <out.xlsx>"""
import glob, json, os, sys
import numpy as np, pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..")]
from content import *; from bench import mint, RAW
J = lambda p: json.load(open(f"{H}/../out/{p}")); V = J("verdicts.json"); C = J("combined.json"); G = J("marginal.json"); B2 = J("lab_blocks.json"); E = {}
for f in glob.glob(f"{H}/../teams/*/entries/*.json"): e = json.load(open(f)); E[e["code"]] = e
R = V["rows"]; assert len(R) == 226 == len({r["code"] for r in R}); M = mint()["best"]
f2 = lambda x: None if x is None or x != x else round(float(x), 2)
pm = lambda g, s: "n/a" if g is None else f"{g:+.2f} ({s:.2f})" if s is not None else f"{g:+.2f}"
TEAM = dict(news="News", volopt="Volatility and options", trend="Trend and trade management", income="Income and other markets", early="Early information", mind="Learning and combining")
def lab(c):
    l = E[c]["lab"]; r = l.get("results") or {}; b = B2.get(c) or {}; mode = l.get("mode")
    g = lambda k: f2((r.get(k) or {}).get("gain")) if isinstance(r.get(k), dict) else None
    if mode: return dict(kind="The rule itself on made-up prices", none=g("noise"), main=g("wild"), second=g("blocks"), strong=None)
    r = r.get("results") if isinstance(r.get("results"), dict) else r
    g = lambda k: f2((r.get(k) or {}).get("gain")) if isinstance(r.get(k), dict) else None
    if g("10% dear") is not None: return dict(kind="options", none=g("fair price"), main=g("10% dear"), second=None, strong=None)
    return dict(kind="Hidden clue as strong as measured" if g("as_measured") is not None else "Hidden clue, moderate strength" if g("moderate") is not None else "Team's own made-up test", none=g("none"), main=g("as_measured") if g("as_measured") is not None else g("moderate"), second=f2(b.get("as_measured", b.get("moderate"))), strong=g("strong"))
D = []
for r in R:
    c, e, x = r["code"], E[r["code"]], r["real"] or {}; l = lab(c); m = G.get(c) or {}; w = x.get("window"); yrs = (pd.Timestamp(w[1]) - pd.Timestamp(w[0])).days / 365.25 if w else None; act = None
    p = f"{RAW}/p226/{c}.parquet"
    if os.path.exists(p) and w: s = pd.read_parquet(p).r[w[0]:w[1]].dropna(); act = round(float(((s - M.reindex(s.index)).abs() > 1e-7).mean()) * 365)
    need = lambda g: None if not (yrs and r["se"] and g and g > 0) else round(max(.1, yrs * (2.486 * r["se"] / g) ** 2), 1)
    ok = r["traded"] and r["gain"] is not None; n1 = need(1.) if ok else None; z = int(r["zone"][0])
    cut = "Size cut" in r["note"] or c in ("S2-V1", "CARRY-K8", "FUNDING-PARK", "ANT-GAP")
    txt = (f"Corrected after review: {pm(r['gain'], r['se'])} points a year. First version, now replaced where it differs: " if cut else "") + e["corrected_result"]
    if c == "MI1-D1": assert ", +1.90 one day late" in txt; txt = txt.replace(", +1.90 one day late", "") + " (The review removed the 'one day late' figure: it only moved finished results by a day.)"
    path = "Closed: rejected in this form" if z == 7 else "Blocked: " + e["blocker"] if z == 6 else "Already in MINT; followed by the running paper test" if r["inside"] else "Not a profit idea; useful for risk limits or forecasts" if z == 4 else "Never traded, so more of the same data cannot help" if not ok else "Points the wrong way as tested; only worth reopening with a new idea" if r["gain"] < 0 and n1 <= 5 else f"Watching forward could show a true +1 point within {max(1, n1):.0f} years" if n1 <= 5 else "Needs more independent markets or a stronger clue; time alone is too slow"
    comb = "Already inside MINT: 0 extra" if r["inside"] else "Not measurable in money" if not ok else ("Verified: 0. " + (f"In the hindsight mix it changes the total by {m['change']:+.2f} ({m['se']:.2f})." if m else "Too little overlap for the mix.") + (f" Picked by the honest yearly choice in {', '.join(m['years_picked'])}." if m.get("years_picked") else ""))
    pk = (e.get("real") or {}).get("poker") or {}; pk = pk.get("bitcoin", {}).get("rule", pk) if isinstance(pk, dict) else {}
    D.append(dict(r=r, e=e, x=x, l=l, m=m, yrs=yrs, act=act, n1=n1, nown=need(r["gain"]) if ok else None, txt=txt, path=path, comb=comb, pk=pk if isinstance(pk, dict) and "won" in pk else {}, ok=ok, meth=", ".join(e["methods"]) if isinstance(e["methods"], list) else str(e["methods"])))
rk = sorted([d for d in D if d["ok"] and not d["r"]["inside"]], key=lambda d: -d["r"]["shrunk"])
for i, d in enumerate(rk, 1): d["rank"] = i
D.sort(key=lambda d: (d["r"]["zone"], -(d["r"]["shrunk"] if d["r"]["shrunk"] is not None and d["r"]["shrunk"] == d["r"]["shrunk"] else -99)))
wb = Workbook(); F = "Arial"; HF = PatternFill("solid", fgColor="1F3A5F"); COL = {1: "C6E5C3", 2: "D9EFD5", 3: "EAF4DA", 4: "D8E8F5", 5: "F4F4F4", 6: "FCE8C8", 7: "F3D3D0"}; line = Border(bottom=Side(style="hair", color="BBBBBB"))
def table(ws, top, head, rows, widths, zone_col=None, wrap=True, height=None):
    for j, h in enumerate(head, 1):
        k = ws.cell(top, j, h); k.font = Font(name=F, bold=True, color="FFFFFF", size=10); k.fill = HF; k.alignment = Alignment(wrap_text=True, vertical="center"); ws.column_dimensions[L(j)].width = widths[j - 1]
    ws.row_dimensions[top].height = 62
    for i, q in enumerate(rows, top + 1):
        for j, v in enumerate(q, 1):
            if isinstance(v, float) and v != v: v = None
            k = ws.cell(i, j, v); k.font = Font(name=F, size=9); k.alignment = Alignment(wrap_text=wrap, vertical="top"); k.border = line
            if isinstance(v, float): k.number_format = "+0.00;-0.00;0.00"
            if head[j - 1].startswith("Uncertainty"): k.alignment = Alignment(wrap_text=True, vertical="top", horizontal="center")
            if j == zone_col and v: k.fill = PatternFill("solid", fgColor=COL[int(str(v)[0])])
        if height: ws.row_dimensions[i].height = height
def title(ws, t, s):
    ws["A1"] = t; ws["A1"].font = Font(name=F, bold=True, size=14); ws["A2"] = s; ws["A2"].font = Font(name=F, size=10, italic=True); ws.sheet_view.showGridLines = False
# 1 all entries, with the columns asked for
A = wb.active; A.title = "All 226"; title(A, "Project 226: every unresolved investigation", "Points = percentage points a year against today's best MINT, after costs. Number in brackets = error. History to 30 June 2025; the locked period was not used.")
hd = ["Code", "Investigation", "Method used", "Original limitation", "Corrected result", "Simulated profit (points a year)", "Real historical profit (points a year, at its own risk)", "Additional annual profit (points a year, at MINT's risk)", "Uncertainty (error; 90% range)", "Combined MINT contribution", "Verdict", "Why this verdict", "Rank (value and evidence)", "Family", "Old verdict"]
def sim(l):
    if l["kind"] == "options": return f"Selling covered options on made-up prices: options 10% too dear {l['main']:+.2f}; fairly priced {l['none']:+.2f}"
    return "No bet to simulate" if l["main"] is None and l["second"] is None and l["none"] is None else f"{l['kind']}: " + "; ".join(f"{n} {v:+.2f}" for n, v in (("harsh worlds", l["main"]), ("worlds built from real blocks", l["second"]), ("no clue" if not l["kind"].startswith("The rule") else "pure noise", l["none"])) if v is not None)
rows = []
for d in D:
    r = d["r"]; raw = None if not d["ok"] or (r["inside"] and (d["x"].get("ablation"))) else f2(d["x"].get("raw_pp"))
    rows.append([r["code"], r["idea"], d["meth"], d["e"]["why_unresolved"], d["txt"], sim(d["l"]), raw if raw is not None else ("In MINT already" if r["inside"] else "Not measured"), f2(r["gain"]) if d["ok"] else "Not measured", f"{r['se']:.2f}; {r['lo']:+.2f} to {r['hi']:+.2f}" if d["ok"] and r["lo"] is not None else "n/a", d["comb"], r["zone"], r["note"] or None, d.get("rank", "In MINT" if r["inside"] else "n/a"), r["family"], r["old"]])
table(A, 4, hd, rows, [15, 34, 18, 34, 60, 32, 14, 14, 20, 34, 20, 36, 10, 18, 16], 11, height=120); A.freeze_panes = "C5"; A.auto_filter.ref = f"A4:{L(len(hd))}{4 + len(rows)}"
# 2 numbers
N = wb.create_sheet("Numbers"); title(N, "The numbers behind each entry", "Blank = not measured. Chance of seeing = how often this much history would reveal a true gain of that size.")
hd = ["Code", "Verdict", "Extra a year at MINT's risk", "Error", "90% low", "90% high", "Extra a year at its own risk", "At doubled costs", "One day late", "Without its best year", "Cautious estimate (allows for luck)", "Chance it is truly positive", "Chance of seeing a true +0.5", "Chance of seeing a true +1", "Chance of seeing its own size", "Years to show +1", "Years to show its own size", "Share of capital used", "Days a year it differs from MINT", "Turnover a year (times account)", "Trades tested", "Share of trades won", "Average win %", "Average loss %", "MINT worst fall %, same days", "New worst fall %", "Bull months", "Bear months", "Sideways months", "Calm months", "Stormy months", "Best months kept %", "From", "To", "p value", "p after all tests (Holm)", "False-find rate", "Forecast p"]
rows = []
for d in D:
    r, x = d["r"], d["x"]; ok = d["ok"]; b = x.get("by_market") or {}; ch = x.get("chance_of_seeing") or {}; pk = d["pk"]; ab = r["inside"] and x.get("ablation"); y = {} if ab else x; q = lambda v: f2(v) if ok else None
    rows.append([r["code"], r["zone"], q(r["gain"]), q(r["se"]), q(r["lo"]), q(r["hi"]), q(y.get("raw_pp")), q(r["x2"]), q(y.get("late_pp")), q(y.get("without_best_year_pp")), q(r["shrunk"]), q(r["chance_positive"]), q(ch.get("+0.5")) if not ab else None, q(ch.get("+1")) if not ab else None, q(x.get("chance_of_seeing_own_size")) if not ab else None, d["n1"], d["nown"], q(x.get("capital_share")), d["act"], q(x.get("turnover_per_year")), pk.get("trades"), f2(pk.get("won")), f2(pk.get("avg_win_pct")), f2(pk.get("avg_loss_pct")), q(x.get("worst_fall_mint")), q(y.get("worst_fall_new"))] + [q(b.get(k)) if not ab else None for k in ("bull", "bear", "sideways", "calm", "stormy")] + [q(y.get("kept_best_months")), *(x.get("window") or [None, None]), None if not ok or r["p"] is None else round(r["p"], 4), None if r["holm"] is None or r["holm"] != r["holm"] else round(r["holm"], 3), None if r["fdr"] is None or r["fdr"] != r["fdr"] else round(r["fdr"], 3), None if r["forecast_p"] is None else round(r["forecast_p"], 4)])
table(N, 4, hd, rows, [15, 24] + [11] * 36, 2, wrap=False); N.freeze_panes = "C5"; N.auto_filter.ref = f"A4:{L(len(hd))}{4 + len(rows)}"; N.row_dimensions[4].height = 75
for row in N.iter_rows(min_row=5, max_row=4 + len(rows)):
    for j in (12, 13, 14, 15, 18, 22): row[j - 1].number_format = "0%"
    for j in (4, 16, 17, 20, 23, 24, 32): row[j - 1].number_format = "0.00" if j == 4 else "0.0"
    for j in (35, 36, 37, 38): row[j - 1].number_format = "0.0000"
# 3 research detail
Q = wb.create_sheet("Research detail"); title(Q, "What each investigation tried, what was missing and what would settle it", "Old estimates are kept as they were written.")
hd = ["Code", "Aim", "Study", "Team", "Why it stayed open", "Was the method right?", "What was missing", "Can it be fixed?", "What was changed", "Another way to ask it", "Old estimate", "Old uncertainty", "Kind of test", "The test", "Best use", "Other uses checked", "Evidence still needed", "Main obstacle", "What would remove it", "What comes next", "Shares its test with"]
S = lambda v: None if v in (None, "", [], {}) else v if isinstance(v, str) else ", ".join(map(str, v)) if isinstance(v, (list, dict)) else str(v)
table(Q, 4, hd, [[d["r"]["code"], d["e"]["aim"], d["r"]["study"], TEAM[d["r"]["team"]], d["e"]["why_unresolved"], d["e"]["method_was_ok"], d["e"]["missing"], d["e"]["fixable"], S(d["e"]["fix"]), S(d["e"]["alternative"]), S(d["e"]["previous_estimate"]), S(d["e"]["previous_uncertainty"]), d["e"]["test_kind"], S(d["e"]["test"]), d["e"]["best_use"], S(d["e"].get("uses_checked")), S(d["e"]["evidence_needed"]), S(d["e"].get("blocker")), S(d["e"].get("unblocks")), d["path"], S(d["e"].get("shares_test_with"))] for d in D], [15, 34, 24, 18, 32, 28, 28, 10, 32, 32, 26, 26, 16, 44, 20, 28, 40, 28, 28, 34, 20], height=105); Q.freeze_panes = "B5"; Q.auto_filter.ref = f"A4:{L(len(hd))}230"
# 4 leaderboard
K = wb.create_sheet("Leaderboard"); title(K, "Profitability leaderboard: every measured idea, small ones included", "Ranked by the cautious estimate, which pulls each result toward the average of all 223 (-0.9) according to its error. Ideas already inside MINT are listed at the end.")
hd = ["Rank", "Code", "Investigation", "Extra a year at MINT's risk", "Error", "Cautious estimate", "Chance truly positive", "At doubled costs", "One day late", "Years to show its own size", "Verdict"]
ins = [d for d in D if d["r"]["inside"]]; lead = rk + ins
table(K, 4, hd, [[d.get("rank", "In MINT"), d["r"]["code"], d["r"]["idea"], f2(d["r"]["gain"]), f2(d["r"]["se"]), f2(d["r"]["shrunk"]), f2(d["r"]["chance_positive"]), f2(d["r"]["x2"]), f2(d["x"].get("late_pp")) if not d["r"]["inside"] else None, d["nown"], d["r"]["zone"]] for d in lead], [8, 18, 60, 13, 9, 12, 12, 12, 12, 13, 34], 11); K.freeze_panes = "C5"; K.auto_filter.ref = f"A4:K{4 + len(lead)}"
for row in K.iter_rows(min_row=5, max_row=4 + len(lead)): row[4].number_format = "0.00"; row[6].number_format = "0%"; row[9].number_format = "0.0"
# 5 combined
W = wb.create_sheet("Combined MINT"); title(W, "Do the ideas add up?", "All at MINT's risk, after costs. Only the first row chooses ideas without knowing the future.")
def cr(n, o, note): return [n, o["window"][0] + " to " + o["window"][1], f2(o["eq_pp"]), f2(o["se"]), f2(o["lo"]), f2(o["hi"]), f2(o["return_mint"]), f2(o["return_new"]), f2(o["worst_fall_mint"]), f2(o["worst_fall_new"]), note]
h, a, o1, ps, ln = C["honest"], C["hindsight_all_positive"], C["hindsight_one_per_family"], C["placebo_no_skill"], C["hindsight_luck"]
table(W, 4, ["System", "Period", "Extra a year", "Error", "90% low", "90% high", "MINT return %", "Combined return %", "MINT worst fall %", "Combined worst fall %", "What it means"], [
 cr("Honest choice, each January from past data only", h, "The fair test. No verified gain."),
 ["Equally complex system without intelligence", "2019-01-01 to 2025-06-30", f2(ps["average"]), f2(ps["sd"]), f2(ps["q05"]), f2(ps["q95"]), None, None, None, None, f"200 copies whose ideas have no skill. {ps['share_as_good']:.0%} did as well as the honest choice."],
 cr(f"All {a['entries']} small positives, chosen in hindsight, held to 30% of MINT's risk", a["joint_capped"], f"Alone they add up to {a['sum_of_single_gains']:+.1f}; at the size used here, {a['sum_scaled']:+.1f}."),
 cr(f"Best one of each family ({o1['entries']}), hindsight, held to 30%", o1["joint_capped"], "Same warning: chosen after seeing the results."),
 ["Luck check: same picking rule on skill-free copies", "2020-07-01 to 2025-06-30", f2(ln["average"]), None, None, f2(ln["q95"]), None, None, None, None, f"On the real ideas the same rule gives {ln['same_rule_real']:+.1f}. {ln['share_as_good']:.0%} of skill-free copies did as well, so the hindsight gain is not evidence."],
 ["Verified extra profit so far", None, 0.0, None, None, None, None, None, None, None, "Nothing has passed a forward test."]], [46, 24, 11, 9, 9, 9, 11, 12, 11, 12, 60])
for row in W.iter_rows(min_row=5, max_row=10): row[3].number_format = "0.00"; [setattr(row[j], "number_format", "0.0") for j in (6, 7, 8, 9)]
W["A13"] = "What each member adds to the hindsight mix (its total without the idea is taken away)"; W["A13"].font = Font(name=F, bold=True, size=11)
for i, c in enumerate(sorted(a["codes"], key=lambda c: -G[c]["change"]), 14):
    for j, v in enumerate((c, None, f2(G[c]["change"]), f2(G[c]["se"])), 1): k = W.cell(i, j, v); k.font = Font(name=F, size=9); k.number_format = "0.00" if j == 4 else "+0.00;-0.00;0.00"
# 6 methods, 7 roadmap, 8 corrections
P = wb.create_sheet("What each method taught"); title(P, "Research capability assessment", "Counts say how many of the 226 entries used the method; an entry can use several.")
cnt = lambda m, z=None: sum(m in d["meth"].split(", ") and (z is None or d["r"]["zone"][0] in z) for d in D)
table(P, 4, ["Method", "Entries", "Ended in groups 1 to 4", "What it did here", "What MINT learned", "Worth"], [[n, cnt(m), cnt(m, "1234"), w, t, v] for n, m, w, t, v in METHODS], [30, 9, 12, 44, 80, 40])
O = wb.create_sheet("Roadmap"); title(O, "Remaining opportunities", "Nothing here starts without your approval. The 'What comes next' column in Research detail covers all 226.")
table(O, 4, ["When", "Entries", "Question", "What would settle it", "Time", "Size of the prize (points a year)"], ROADMAP, [34, 34, 44, 54, 28, 34])
X = wb.create_sheet("Errors and limits"); title(X, "Errors found, failed attempts and limits", "Original results stay unchanged in their own reports."); table(X, 4, ["Where", "What"], MISTAKES, [16, 130])
# 0 summary
Y = wb.create_sheet("Summary", 0); title(Y, "Project 226: summary", "Counts below are formulas on the 'All 226' sheet."); from_ = "'All 226'!$K$5:$K$230"
Z = list(V["zones"]); MEAN = ["Passed a forward test on new data", "Its whole range is above zero (this one is already in MINT)", "Above zero, also at doubled costs, but inside the error", "Forecasts something real, without a proven profit", "The data cannot say yes or no", "Cannot be tested with what is available", "Its whole range is below zero in this form"]
table(Y, 4, ["Group", "Entries", "Meaning"], [[z, f'=COUNTIF({from_},A{5 + i})', MEAN[i]] for i, z in enumerate(Z)] + [["Total", "=SUM(B5:B11)", "Must be 226"]], [44, 12, 80], None)
for i in range(7): Y.cell(5 + i, 1).fill = PatternFill("solid", fgColor=COL[i + 1])
notes = ["How to read it", "One point = one percentage point of extra return a year, at the same risk as today's best MINT.", "The error is one standard error. A gain smaller than about twice its error can be luck.", "Real results are estimates on history that was used before. Simulated profit shows what a method can do in made-up markets, not what it earns.", "The best MINT (version 1 plus SPLIT-1) is unchanged: 25.7% a year, worst fall 10.6%, January 2020 to June 2025.", "Harsh worlds are hard for MINT itself (reward for risk 0.74, against 1.71 in reality and 1.62 in worlds built from real blocks), so read both columns.", "Rejected means rejected in the tested form. Every verdict was set by one script, then checked by two independent reviewers."]
for i, t in enumerate(notes, 15): Y.cell(i, 1, t).font = Font(name=F, size=10, bold=i == 15)
for ws in wb: ws.sheet_properties.tabColor = "1F3A5F"; ws.page_setup.orientation = "landscape"; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True
wb.save(sys.argv[1]); q = pd.read_excel(sys.argv[1], sheet_name="All 226", header=3); assert len(q) == 226 and q.Code.nunique() == 226 and set(q.Code) == set(pd.read_csv(f"{H}/../out/master.csv").Code); print("226 of 226", [ws.title for ws in wb]); print([(d["r"]["code"], round(d["r"]["shrunk"], 2)) for d in rk[:20]])
json.dump({d["r"]["code"]: d["path"] for d in D}, open(f"{H}/../out/next_steps.json", "w"), indent=0)
from collections import Counter; import re; print(Counter(re.sub(r"\d+", "N", d["path"]) for d in D))
