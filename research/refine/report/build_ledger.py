"""Merge every team ledger, the coverage table, the registry and the corrections into one workbook."""
import csv
import glob

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

FIELDS = ['id', 'kind', 'question', 'result', 'error', 'p', 'word', 'reason_it_ended']


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return x


def sheet(wb, name, head, rows, widths):
    s = wb.create_sheet(name)
    s.append(head)
    for r in rows:
        s.append(r)
    for row in s.iter_rows():
        for c in row:
            if isinstance(c.value, str) and c.value.startswith('='):
                c.data_type = 's'
            c.alignment = Alignment(wrap_text=True, vertical='top')
    for c in s[1]:
        c.font = Font(bold=True, color='FFFFFF')
        c.fill = PatternFill('solid', fgColor='1F3A5F')
    s.freeze_panes = 'A2'
    s.auto_filter.ref = s.dimensions
    for i, w in enumerate(widths, 1):
        s.column_dimensions[get_column_letter(i)].width = w


def table(path):
    with open(path) as f:
        rows = [r for r in csv.reader(f) if r]
    return rows[0], rows[1:]


wb = Workbook()
wb.remove(wb.active)
rows, count = [], {}
for p in sorted(glob.glob('*/LEDGER.csv') + glob.glob('review/*/LEDGER.csv')):
    team = p[:-len('/LEDGER.csv')]
    with open(p) as f:
        for r in csv.DictReader(f):
            v = [num(r.get(k) or '') if k in ('result', 'error', 'p') else (r.get(k) or ('none given' if k == 'word' else '')) for k in FIELDS]
            rows.append([team] + v)
            count[team] = count.get(team, 0) + 1
sheet(wb, 'Ledger', ['Team', 'Id', 'Kind', 'Question', 'Result', 'Error', 'p', 'Status', 'Why it ended'],
      rows, [12, 9, 18, 60, 22, 14, 12, 30, 45])
sheet(wb, 'Brief coverage', *table('audit/out/coverage.csv'), [8, 45, 12, 50, 60])
sheet(wb, 'Task registry', *table('REGISTRY.csv'), [12, 12, 50, 40, 45, 20])
with open('CORRECTIONS.md') as f:
    fix = [[x.strip() for x in line.strip().strip('|').split('|')] for line in f
           if line.startswith('|') and '---' not in line]
sheet(wb, 'Corrected figures', fix[0], fix[1:], [20, 55, 60, 25])
wb.save('MINT_refinement_ledger.xlsx')
print(len(rows), 'lines', count, 'without status:', sum(r[7] == 'none given' for r in rows))
