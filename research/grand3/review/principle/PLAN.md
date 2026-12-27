# Plan of the Devil's Advocate for P5, P6, P8, P9 (25 December 2026, written before any of my own outcomes)
P9: own rebuild from the words: collect from raw Binance minute bars every minute in which a pair traded 2.5% or more under fair value, with the minutes around it (`code/collect.py`), then apply the rule and its variants offline (`code/p9x.py`).
Months: the eight confirm months, plus five months that team "principle" never opened, fixed now: 2023-07, 2024-01, 2024-06, 2024-12, 2025-05.
Attacks fixed now: order one minute older; exit one minute later, at the low of the exit minute, at the bid (trades by sellers); fee of three trades plus spread; tick measured another way; bars with no seller; stale prices; best days out; money rule on months not used for design; accounts of $10,000 and $100,000.
P5/P8: count of market-wide events; the rule on broken coins. P6: own book, skip days, dating of asset values, dividends, stale prices.
Falls if the figure under fair changes is at or below 0 or within one error of it.
