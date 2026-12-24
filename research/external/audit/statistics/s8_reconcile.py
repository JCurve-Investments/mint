"""Written after opening the other thread's feasibility and validation reports: same settings as theirs, and the combined forward view."""
import json, sys, numpy as np
from s1_drawdown import need, floor_sharpe
c = .026; O = {"with their settings (cash 2.6%, daily): mine against theirs": {
    "30/1, 5.5 years, half": [round(need(.3, .01, 5.5, .5, 365, c)[0], 2), 7.9], "30/1, 5.5 years, nine in ten": [round(need(.3, .01, 5.5, .9, 365, c)[0], 2), 9.1], "30/1, 1 year, half": [round(need(.3, .01, 1, .5, 365, c)[0], 2), 6.6],
    "30/5, 5.5 years, half": [round(need(.3, .05, 5.5, .5, 365, c)[0], 2), 3.2], "10/1, 5.5 years, half": [round(need(.1, .01, 5.5, .5, 365, c)[0], 2), 3.6]}, "best possible sizing under a hard 1% floor, cash 2.6%": round(floor_sharpe(.3, .01, np.log(1 + c)), 2)}
v, cash = .147, .035; gro = lambda s: 100 * (np.exp(np.log(1 + cash) + s * v - v * v / 2) - 1)
O["forward, my judgement from the discounts: Sharpe above cash .75, error .35"] = dict(growth=round(gro(.75), 1), ten_to_ninety=[round(gro(.75 - 1.28 * .35), 1), round(gro(.75 + 1.28 * .35), 1)], one_five_year_stretch_in_ten_below=round(gro(.75 - 1.28 * (.35**2 + .2)**.5), 1), chance_five_years_below_cash=round(float(__import__("scipy.stats").stats.norm.cdf(-(.75 - v / 2) / (.35**2 + .2)**.5)), 2), sharpe_that_gives_14=round((np.log(1.14 / (1 + cash)) + v * v / 2) / v, 2))
json.dump(O, open(sys.argv[1], "w"), indent=1); print(json.dumps(O, indent=1))
