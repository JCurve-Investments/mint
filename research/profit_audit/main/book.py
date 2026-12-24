"""Writes MINT_profit_audit.xlsx from the audit's own output files. Run after tables.py, freq.py, tax.py and final.py."""
from runs import *
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter
TX = pickle.load(open("tax.pkl", "rb")); N = json.load(open("out/numbers.json")); ORDER = list(N)
wb = openpyxl.Workbook(); wb.remove(wb.active)
def sheet(name, note, blocks, widths=None, formats=None):
    ws = wb.create_sheet(name); ws["A1"] = note; ws["A1"].alignment = Alignment(wrap_text=True, vertical="top"); ws.merge_cells("A1:H1"); ws.row_dimensions[1].height = 62; r = 3
    for head, rows in blocks:
        for j, h in enumerate(head, 1):
            c = ws.cell(r, j, h); c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="2F4858"); c.alignment = Alignment(wrap_text=True, vertical="center")
        for row in rows:
            r += 1
            for j, v in enumerate(row, 1):
                if isinstance(v, np.generic): v = v.item()
                c = ws.cell(r, j, v)
                if isinstance(v, float): c.number_format = (formats or {}).get(j, "#,##0.0")
        r += 3
    for j in range(1, ws.max_column + 1): ws.column_dimensions[get_column_letter(j)].width = (widths or {}).get(j, 34 if j == 1 else 16)
    return ws
best = N[BEST]; orig = N["Original MINT"]
sheet("Read me", "MINT profit, cost and tax audit, 24 December 2026. Every return is a historical simulation, 1 Jan 2020 to 26 Jun 2025, $10,000 start, unless a sheet says otherwise. Tax figures are hypothetical scenarios, not advice.", [(["Sheet", "What it holds"], [["Reported returns", "The published figures and what each one measures"], ["Same terms", "Every version with the same dates, start, costs and monthly balancing"], ["Accounts", "Full $10,000 accounts: Bitcoin and gold as separate accounts, and the combined account"], ["Combined split", "The best MINT combined account split into its Bitcoin and gold parts"], ["Cost stress", "Doubled and tripled costs, rough execution, exchange cost sets"], ["Trading more", "Faster and slower trading rules, Bitcoin half changed only"], ["Tax", "Illustrative after-tax results"], ["Best MINT orders", "Every simulated order"], ["Best MINT daily", "Account value at the end of each day"]])], {1: 24, 2: 90})
sheet("Reported returns", "Compound means yearly growth that builds on itself. Simple average is the mean daily return times 365. Only compound figures should be compared with each other.", [(["Published figure", "What it measures", "From", "To", "Compound % a year", "Simple average % a year"], [["25.7", "Best MINT", "2020-01-01", "2025-06-26", 25.68, 23.8], ["27.4", "Best MINT", "2016-01-01", "2025-06-30", 27.42, 25.2], ["26.7", "Best MINT, simple average", "2015-07-20", "2025-06-30", 29.24, 26.66], ["29.2", "Best MINT", "2015-07-20", "2025-06-30", 29.24, 26.66], ["19.2", "Best MINT", "2021-01-01", "2025-05-31", 19.16, 18.38]])], {2: 30}, {5: "0.00", 6: "0.00"})
sheet("Same terms", "Costs include the gold fund fee and hedge set-up that the published figures left out. Balanced to half Bitcoin, half gold each month.", [(["Version", "Gross % a year", "Net % a year", "Max daily drawdown %", "Sharpe", "Net if all have the hedge", "Net if none has it"], [[s, N[s]["gross"]["cagr"], N[s]["base"]["cagr"], -N[s]["base"]["maxdd"], N[s]["base"]["sharpe"], N[s]["with_book"]["cagr"], N[s]["no_book"]["cagr"]] for s in ORDER])], None, {5: "0.00"})
A = pd.read_csv("accounts.csv")
lab = dict(gross_trading_profit="Gross trading profit $", buying_fees="Buying fees $", selling_fees="Selling fees $", spread_slippage="Spread and slippage $", net_funding="Net funding income $", interest="Interest on idle cash $", other="Other expenses $", net_profit_before_tax="Net profit before tax $", realised="Profit already taken $", unrealised="Profit not yet taken $", open_position_value="Open positions $", cash="Cash $", ending_value="Ending value $", growth="Net return % a year", maxdd="Max daily drawdown %", sharpe="Sharpe", rule_trades="Rule trades", reset_trades="Balancing trades", turnover="Turnover a year (x)")
S0 = A[A.part != "Combined"]; keep = ["ending_value", "growth", "maxdd", "sharpe"]
C = A[A.part == "Combined"]
sheet("Accounts", "Top: one $10,000 account per strategy holding both assets. Cash plus open positions equals the ending value, and $10,000 plus net profit equals it too. Bottom: separate $10,000 accounts that hold only Bitcoin or only gold.", [(["Combined account"] + list(C.strategy), [[lab[k]] + [abs(float(x)) if k == "maxdd" else float(x) for x in C[k]] for k in lab] + [["Check: start + net profit - ending value"] + [round(10000 + p - e, 4) for p, e in zip(C.net_profit_before_tax, C.ending_value)]] + [["Check: cash + positions - ending value"] + [round(p + q - e, 4) for p, q, e in zip(C.cash, C.open_position_value, C.ending_value)]]), (["Separate $10,000 account", "Holds"] + [lab[k] for k in keep], [[r.strategy, r.part, r.ending_value, r.growth, abs(r.maxdd), r.sharpe] for r in S0.itertuples()])])
B = A[A.strategy == BEST].set_index("part")
sheet("Combined split", "What Bitcoin and gold each contributed inside the one combined best MINT account. The split adds up to the combined column.", [(["Best MINT", "Bitcoin part", "Gold part", "Combined"], [[lab[k]] + [float(B.loc[p, k]) for p in ("Bitcoin", "Gold", "Combined")] for k in lab if k not in ("cash", "ending_value", "growth", "maxdd", "sharpe")])])
cg = lambda v: float(v["cagr"] if isinstance(v, dict) else v[0])
sheet("Cost stress", "Net return, % a year. Rough execution = double slippage, one hour late, 10% of orders missed; average of 16 random draws. The exchange cost sets are judgements built from search results, not opened fee pages.", [(["Version", "Normal", "Trading costs x2", "Trading costs x3", "All costs x2", "All costs x3", "Rough", "Rough x2", "Rough x3", "Large global exchange, actual funding", "Indian exchange", "Indian, no hedge", "Pessimistic"], [[s] + [cg(N[s][k]) for k in ("base", "double", "triple", "all_double", "all_triple", "rough", "rough2", "rough3", "glob", "india", "india_nobook", "pess")] for s in ORDER])])
F = json.load(open("freq.json"))
sheet("Trading more", "Only the Bitcoin half changes. Columns up to 'Net return' are % a year of that half; the last three are the whole account at normal, doubled and tripled costs. Published accounting. Picked after seeing results, so nothing here is adopted.", [([f"Rule, from {y}", "Orders a year", "Turnover (x)", "Gross return", "Cost", "Net return", "Account, costs x1", "Account, costs x2", "Account, costs x3", "Share of 12 best months caught %"], [[k] + [v[y][c] for c in ("orders", "turnover", "gross", "cost", "net1", "acct1", "acct2", "acct3", "caught_best12")] for k, v in F.items()]) for y in ("2020", "2016")])
name = {"S1": "A. Winning trades taxed at 31.2%, losses ignored", "S2": "B. Futures as speculative business income", "S1net": "C. Yearly netting at 31.2% (not supported by the wording)"}
sheet("Tax", "Hypothetical: a resident of India already paying the 30% rate, 2026-27 rules applied to past years, no funding hedge. Rules read from search extracts only. Rupee movements are not modelled. Confirm with a chartered accountant.", [(["Version", "Costs", "Scenario", "Before tax % a year", "After tax % a year", "Ending value after tax $", "Tax paid $"], [[s, c.capitalize(), name[k]] + [float(x) for x in TX[c, s, k][:4]] for s in ORDER for c in ("published charges", "India costs") for k in name])], {3: 52, 2: 20})
for title, f in (("Best MINT orders", "best_mint_orders.csv"), ("Best MINT daily", "best_mint_daily.csv")):
    d = pd.read_csv(f); d = d.rename(columns={"Unnamed: 0": "day", "0": "account value $"}); d = d.astype(object).where(d.notna(), None)
    ws = sheet(title, "Simulated best MINT account, 1 Jan 2020 to 26 Jun 2025, UTC. Reason 'rule' is a strategy trade; the rest are monthly balancing trades." if "orders" in title else "Simulated account value at the end of each day, UTC.", [(list(d.columns), d.values.tolist())], {1: 22}, {4: "0.000000", 5: "0.000000", 6: "#,##0.00", 7: "#,##0.00", 8: "0.0000", 9: "0.0000", 10: "#,##0.00", 11: "#,##0.00"} if "orders" in title else {2: "#,##0.00"}); ws.freeze_panes = "A4"
wb.save("out/MINT_profit_audit.xlsx")
