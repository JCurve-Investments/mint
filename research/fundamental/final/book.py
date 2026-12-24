"""All FUNDAMENTAL-1 numbers in one workbook."""
import csv, json, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
R = "/home/user/mint/research/fundamental"; J = lambda p: json.load(open(f"{R}/{p}"))
W = Workbook(); W.remove(W.active)
def sheet(name, note, head, rows, widths):
    s = W.create_sheet(name); s["A1"] = note; s["A1"].font = Font(italic=True); s.append([]); s.append(head)
    for c in s[3]: c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F3A5F"); c.alignment = Alignment(wrap_text=True, vertical="top")
    for r in rows: s.append(r)
    for i, w in enumerate(widths): s.column_dimensions[get_column_letter(i + 1)].width = w
    for row in s.iter_rows(min_row=4):
        for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")
    s.freeze_panes = "B4"
H = ["Team", "Test", "What was tested", "Result", "Error", "Unit", "p (one-sided)", "p after correcting for all 14", "At doubled costs", "Extra points a year beside MINT", "Reviewer", "Verdict"]
T = [
 ["Methods", "C1", "Do the 215 old ideas together hold more winners than luck gives, before costs?", 25, None, "ideas past the line (luck 13)", .040, .48, "after costs 14 ideas, p .45", None, "Reproduced", "Not confirmed"],
 ["Professional research", "C1", "Value, strength, quality, low risk in 18 countries, 2005 on", .40, .24, "Sharpe after costs", .049, .54, -.93, "-0.4 (0.9)", "Reproduced; costs are an input", "No gain shown"],
 ["Professional research", "C2", "Back share styles that did well last year", -2.14, .34, "Sharpe after costs", 1, 1, -5.40, "-9.3 (1.4)", "Not checked", "No gain shown (cost is an upper bound)"],
 ["Professional research", "C3", "153 weak clues combined cautiously", -3.84, .29, "Sharpe after costs", 1, 1, -8.65, "-16.7 (2.1)", "Not checked", "No gain shown (cost is an upper bound)"],
 ["Professional research", "C4", "Bond carry in 22 countries, 1976 on", .40, .16, "Sharpe after costs", .008, .104, .19, "0.0 (1.5)", "Reproduced; leans on five small markets", "Not confirmed"],
 ["Missing information", "C1", "Treasury bonds around auctions, 2009 on", .10, .21, "Sharpe after costs", .321, 1, -.34, "-0.6 (0.8)", "Reproduced", "No gain shown"],
 ["Missing information", "C2", "New coins against older coins, 2021 on", .09, .55, "Sharpe after costs", .433, 1, .00, "+0.9 (1.2)", "Not checked", "No gain shown"],
 ["Missing information", "C3", "Shares in even weeks of the Fed calendar, 2017 on", -.76, .36, "Sharpe after costs", .982, 1, -.92, "-1.8 (0.8)", "Reproduced", "Ruled out"],
 ["Architecture", "C1", "Size in proportion to trend strength, 372 markets", -.013, .021, "Sharpe, new less old", .73, 1, "same", "-5.0 (2.4)", "Reproduced", "No gain shown"],
 ["Architecture", "C2", "Stay out of weak trends, 372 markets", -.015, .015, "Sharpe, new less old", .84, 1, "same", "-1.2 (1.7)", "Not checked", "No gain shown"],
 ["Architecture", "C3", "All risk in the strongest third of trends", -.071, .054, "Sharpe, new less old", .91, 1, "same", None, "Not checked", "No gain shown"],
 ["Tax and costs", "C1", "90-day trend beats 30-day after a no-relief tax, 212 coins", -6.9, 6.2, "points a year", .87, 1, -6.2, None, "Not checked", "No gain shown"],
 ["Tax and costs", "C2", "The same tax moves the comparison toward slower rules", 4.3, 1.0, "points a year", .0002, .0028, 4.3, None, "True almost by construction", "Not a profit finding"],
 ["Independent rebuild", "C1", "Gold trend rule on 1971-2000", 1.75, 1.29, "points a year", .084, .84, 1.69, None, "Not checked", "No gain shown"]]
sheet("Registered tests", "The 14 tests fixed before any result. Sharpe = reward per unit of risk. Error = one standard error.", H, T, [22, 7, 48, 10, 8, 24, 10, 14, 16, 18, 28, 26])
m = J("arch/results.json")["mint"]; rows = []
for k, v in m.items():
    if isinstance(v, dict) and "pp" in v: rows.append([k, v["pp"], v.get("se"), v.get("lo"), v.get("hi"), (v.get("since2020") or [None])[0], v.get("x2"), v.get("sharpe"), v.get("fall"), v.get("kept")] + [(v.get("by_market") or {}).get(q) for q in ("bull", "bear", "sideways", "calm", "stormy")])
rows.sort(key=lambda r: -r[1]); print(len(rows)); [print(r[:9]) for r in rows]
sheet("Designs against MINT", "Every changed design against current MINT at the same risk, July 2015 to June 2025, points a year after costs. Used history: estimates only.", ["Design", "Points a year", "Error", "90% low", "90% high", "Since 2020", "Doubled costs", "Sharpe", "Worst fall %", "Best months kept %", "Bull", "Bear", "Sideways", "Calm", "Stormy"], rows, [44] + [11] * 14)
C = J("final/compare.json"); sheet("Accounts against MINT", "Every saved daily account or added income stream, re-measured by one script (final/compare.py) at MINT's risk.", ["Account", "From", "To", "Points a year", "Error", "90% low", "90% high", "p", "Sharpe MINT", "Sharpe new", "Worst fall MINT %", "Worst fall new %"], [[k, *v["window"], v["eq_pp"], v["se"], v["lo"], v["hi"], v["p"], v["sharpe_mint"], v["sharpe_new"], v["worst_fall_mint"], v["worst_fall_new"]] for k, v in sorted(C.items(), key=lambda t: -t[1]["eq_pp"])], [34] + [12] * 11)
def fromcsv(name, note, path, w):
    r = list(csv.reader(open(f"{R}/{path}"))); f = lambda x: float(x) if x.replace(".", "", 1).replace("-", "", 1).isdigit() else x
    sheet(name, note, r[0], [[f(x) for x in q] for q in r[1:]], w + [14] * (len(r[0]) - len(w)))
fromcsv("After tax", "Hypothetical tax cases, not advice; no official page opened. Growth % a year. Funding-pair figures depend on set-up (see Corrections).", "taxcost/after_tax.csv", [44, 18, 12])
fromcsv("Tax rules", "Status of every rule used.", "taxcost/tax_rules.csv", [70, 20, 40, 60])
fromcsv("Information sources", "42 sources: what each shows, when, and whether it could pay.", "info/sources.csv", [30, 40, 30, 30])
s = W.create_sheet("Corrections"); s.column_dimensions["A"].width = 140
for l in open(f"{R}/CORRECTIONS.md"): s.append([l.strip().replace("**", "").lstrip("# ")])
for r in s.iter_rows():
    for c in r: c.alignment = Alignment(wrap_text=True)
os.makedirs("/mnt/project-files/fundamental1", exist_ok=True); W.save("/tmp/work/lead/MINT_fundamental_audit.xlsx")
