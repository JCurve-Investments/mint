"""Builds standards.json: question, information, horizon, outcome, baseline, score, pass mark, worth and waiting time for every capability.

  python3 standards.py        reads out/past.json and out/worth.json. The pass marks come from worth.json, never from the past score.
"""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
P, V = (json.load(open(f"{HERE}/out/{n}.json")) for n in ("past", "worth"))
NAME = {"btc": "Bitcoin", "gold": "Gold"}
YEARS = {"btc": 7.5, "gold": 20.5}
SEEN = {"btc": "daily prices up to 00:00 UTC of the day it is written, one day before the window starts", "gold": "New York closes up to the last finished session, one close before the window starts"}
FALL = {"btc": "10%", "gold": "4%"}
LOOKS, TESTS, ALPHA, POWER = 3, 9, .05, .80
Z = 2.90 + .84                              # one-sided 5% over 9 tests and 3 looks, and 80% power


def spec(a):
    return {
        "direction": ("Directional forecasting", "Will the price be higher 5 days on?", "5 days (Bitcoin) or 5 sessions (gold)", "close at the end of the window above the close at its start",
                      "past share of rising windows", "trend on or off", "link"),
        "magnitude": ("Expected size of the move", "How large will the move over 5 days be, up or down?", "5 days or sessions", "absolute return over the window",
                      "sizes scaled by the 365-day swing", "sizes scaled by the 20-day swing that sets MINT's position", "skill"),
        "continuation": ("Trend continuation", "The trend is on. Does waiting for the rule's own exit beat leaving at the next close?", "until the trend goes off", "price at the rule's exit above the next close",
                         "past share of trades where waiting paid", "strength of the trend, strong or weak", "link"),
        "false_start": ("False breakout", "A trend has just switched on. Will this trade lose after costs?", "the whole trade", "net result of the trade at or below zero",
                        "past share of losing trades", "swing above or below its usual level", "link"),
        "expected_profit": ("Expected profit after costs", "What will this trade earn, net, per unit of swing?", "the whole trade", "net result divided by the swing at entry",
                            "average of all past trades", "average of past trades in the same swing group", "link"),
        "risk": ("Risk anticipation", f"Will the price close {FALL[a]} or more below today's start within 10 days?", "10 days or sessions", f"any close in the window at least {FALL[a]} lower",
                 "past share of windows with such a fall", "that share, given today's swing", "link"),
    }


out = []
for a in ("btc", "gold"):
    for k, (title, q, h, o, base, mint, score) in spec(a).items():
        x = P[a][k]
        if score == "link":
            need, planted = V[a][k]["link_for_one_point"], V[a][k]["planted_link_for_one_point"]; reach = planted is not None and planted < .75
            mark = round(need, 3 if need < .1 else 2) if reach else None
            value, err = x["link"], x["link_error"]; unit = max(err, 1 / math.sqrt(x["separate"])) * math.sqrt(YEARS[a])
            worth = V[a][k]; L = [.05, .1, .15, .2, .3, .5, 1.]; g = [worth[str(z)][0] for z in L]
            money = f"made-up forecast of strength .10: {g[1]:+.1f}, .20: {g[3]:+.1f}, .30: {g[4]:+.1f}, .50: {g[5]:+.1f}, perfect: {g[6]:+.1f} points a year for MINT"
            text = f"link of what the forecast adds to the baseline with what the baseline missed, at least {mark}" if reach else "none: even near-perfect skill is worth about one point a year or less"
        else:
            mark, value, err = .05, x["skill"], x["skill_error"]; unit = err * math.sqrt(YEARS[a]); reach = True
            money = "0 to 0.6 points a year at best (Round IV); its use is position size and warnings"
            text = "error at least 5% smaller than the baseline's, and the stated 80% range holds 75% to 85% of moves"
        yrs = (Z * unit / mark) ** 2 if reach else None
        out.append(dict(id=k, asset=a, capability=title, question=q, known=SEEN[a], horizon=h, outcome=o, baseline=base, mint_now=mint, score=score, minimum=mark, minimum_text=text, money=money,
                        past=dict(value=round(value, 3), error=round(err, 3), separate=x["separate"], period=f"{P[a]['from'][:4]} to June 2025", reaches=bool(reach and value >= mark)),
                        years_to_confirm=yrs and round(yrs, 1), chance_in_3_years=yrs and round(.5 * math.erfc(-(mark / (unit / math.sqrt(3)) - 2.90) / math.sqrt(2)), 2),
                        evidence=f"new days only, looks after 12, 24 and 36 whole months, at least {20 if k in ('continuation', 'false_start', 'expected_profit') else 30} separate cases, value at least 2.90 errors above zero (5% shared over nine skills and three looks), then a second person's rebuild"))
    if k == "magnitude": out[-1]["note"] = "The 5% mark is a judgement: smaller gains change MINT's position size by less than its own no-trade band."
    if k in ("direction", "risk"): out[-1]["past"]["link_all_days"] = round(P[a][k]["link_all_days"], 3); out[-1]["known"] += "; scored on days when the trend is on"
    c = P[a]["calibration"]
    out.append(dict(id="calibration", asset=a, capability="Honest confidence", question="When MINT says 60%, does it happen 60 times in 100?", known=SEEN[a], horizon="those of the forecasts above", outcome="yes or no answers of direction, continuation, false breakout and risk",
                    baseline="always stating the plain past share", mint_now="the stated chances of the four forecasts", score="gap", minimum=None, minimum_text="gap between said and came no larger than an honest forecaster saying the same numbers would show 19 times in 20",
                    money="none by itself; it decides if a stated chance may ever be used", past=dict(value=round(c["value"], 3), honest_limit=round(c["honest_limit"], 3), baseline=round(c["baseline"], 3), separate=c["separate"], period=f"{P[a]['from'][:4]} to June 2025", reaches=c["value"] <= c["honest_limit"]), years_to_confirm=None, chance_in_3_years=None, evidence="new days only, at each look, at least 30 separate cases; honesty can be refuted, never proven"))
    s = {k: (P[a][k]["spoke_share"], P[a][k]["gain_when_speaking"]) for k in ("direction", "continuation", "false_start", "expected_profit", "risk")}
    out.append(dict(id="silence", asset=a, capability="Knowing when it can't know", question="Has this forecast beaten the plain past share by more than chance so far? If not, say 'no reliable prediction'.", known="only its own finished forecasts", horizon="as the forecast", outcome="error gain when it speaks",
                    baseline="always speaking", mint_now="a fixed rule: speak at 95% certainty and at least 100 separate windows or 20 trades", score="gain when speaking", minimum=0., minimum_text="error gain above zero when it speaks; silent on every forecast without skill",
                    money="protects from acting on noise; no profit of its own", past=dict(speaks={k: round(v[0], 2) for k, v in s.items()}, gain={k: None if v[1] is None else round(v[1], 3) for k, v in s.items()}, period=f"{P[a]['from'][:4]} to June 2025",
                    value=None, reaches=all(v[1] is None or v[1] > 0 for v in s.values())), years_to_confirm=None, chance_in_3_years=None, evidence="new days only, at each look, at least 30 days on which it spoke; reported, no confirmation possible"))
json.dump(dict(looks_months=[12, 24, 36], tests=TESTS, alpha=ALPHA, z_per_look=2.90, rows=out), open(f"{HERE}/standards.json", "w"), indent=1)
if __name__ == "__main__":
    for r in out: print(r["asset"], r["id"], "min", r["minimum"], "past", {k: v for k, v in r["past"].items() if k != "period"}, "years", r["years_to_confirm"], r["chance_in_3_years"])
