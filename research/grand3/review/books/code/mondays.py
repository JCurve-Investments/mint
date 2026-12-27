"""On which days of 2027 will the daily check (13:21 UTC) call FWD-MIX late, if FRED shows a T-bill rate at 21:17 UTC on the next bank day, as it does now? Holidays appear as empty rows with the next rate."""
from datetime import date, timedelta as T
one = T(1); H = {date(2027, *x) for x in ((1, 1), (1, 18), (2, 15), (5, 31), (6, 18), (7, 5), (9, 6), (10, 11), (11, 11), (11, 25), (12, 24))} | {date(2026, 12, 25)}; bank = lambda d: d.weekday() < 5 and d not in H
def nxt(d):
    d += one
    while not bank(d): d += one
    return d
seen = lambda b: nxt(b) if bank(b) else nxt(nxt(b))                      # day on which (evening) the row of weekday b appears
def end(today):
    d = date(2027, 1, 1)
    while d < today and ((d - one).weekday() > 4 or seen(d - one) < today): d += one
    return d - one
A = {n: [] for n in (2, 3, 4, 5)}; late = []; d = date(2027, 1, 4)
while d <= date(2027, 12, 31):
    e = end(d); [A[n].append(d) for n in A if e < d - T(n)]; late += [d] if (d - e).days > 4 else []; d += one
print({f"no row since {n} days": (len(v), "Mondays", sum(x.weekday() == 0 for x in v)) for n, v in A.items()}, "first alarms", [str(x) for x in A[2][:5]], "| mix.py's own LATE:", len(late), [str(x) for x in late])
