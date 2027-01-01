# Frozen 1 January 2027, before 2017 was opened
Design 1, forms looked at: 15 cells (3 forms x 5 universes). Best net t on days to 2016: **oil, F3** (WTI + Brent, size = move / its 60-day swing, cap 2; in 14:00 out 14:30 New York, in 19:00 out 19:30 London), net Sharpe 1.16, t 3.0, gross +7.83 bp (1.84).
Marks as in PLAN.md. WTI minutes end 1 December 2023; then Brent alone.
fc8c6dfec417f9b32a4509d19533e58d21bb3debdeb39a87ec635a17c508b051  PLAN.md
bbd071c92678cac8ed67f66a029aecbdea6f935005596f9657bf205f01f94c64  lib.py
a94df1a8946f52ffd02980bcf7590698388d2325f32dc8ec58a4d0eab6dd1858  score1.py
d5ded0118b61a37ac1208ec05fc6305053bc8a3c1e51a1c72e903c5e1dc77aa9  hd.py

# Design 2, frozen before its 2017+ opening
8 cells looked at. Chosen: **last hour's fall (15:00 to 16:00), buy S&P, Nasdaq, Dow at 16:05, out at 03:00 New York next trading day**; net Sharpe .73 (t 2.0), gross +4.11 bp (1.86) to 2016. Command: score2.py open hour 180 falls
2fb10c703ad36f0048f619e6d460d34e569e38fcd8928ce718c2016bd890571c  PLAN.md
e09db8f11b37654325f5188af7179ffbd7affa8ee047c15a65a77e2323078624  lib2.py
e8a111ca207a43f7746c12dcb065cf63b16fea44a159470cae48de3313bc62d0  score2.py
