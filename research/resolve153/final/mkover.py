"""Audit corrections, each with its reason -> final/overrides.json"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); C = {}
def s(c, k, w): C[c] = {"class": k, "why": w}
for c in ("BEHIND-HALF", "Q2-JUMP", "Q6-HIGH", "GOLD-CALM"): s(c, 5, "Audit: it loses on average on other markets, but a small gain for Bitcoin or gold themselves cannot be excluded. Not worth more data.")
s("SWITCH", 5, "Audit: loses on average on other pairs, but a small gain for MINT cannot be excluded. It also makes bad months 14% larger, so it should not be used."); s("TM-BANDIT", 5, "Audit: loses on average on other pairs, but a small gain for MINT cannot be excluded.")
s("FULLMODEL-GOLD", 5, "Audit: the upper end is about zero and the second data set covers the same years, so it is not separate evidence."); s("JUMPS", 5, "Audit: the loss is shown for other coins. Bitcoin's own edge is about as large as its cost.")
s("NEWS-RULES", 5, "Audit: Bitcoin's own result is too imprecise, and the company-news word lists are a stand-in."); s("DIP-HEDGE", 5, "Audit: it does not protect in the months when the trend loses (-0.94%, error 0.17). As extra income it is still open.")
s("REV1-STATE", 2, "Audit: own and new evidence together give an 86% chance. It is the same bet as TM-BTC1M and already inside MINT, so it adds 0. The new evidence is before costs.")
s("TM-BTC1M", 2, "Audit agrees. Already inside MINT, so it adds 0. Every length from 10 to 90 days is slightly positive on other coins, but none is proven.")
s("TM-CARRY", 5, "Audit: with all evidence the chance is 74%, below the 80% line. As a swap for MINT's own funding part it adds only +0.13 (0.21), and -0.2 without 2021 as an extra book.")
s("LIQUIDITY-BTC", 5, "Narrow miss: 78% against the 80% line. First on the waiting list.")
s("FUNDING-PARK", 5, "Meets the numbers of class 2, but the sign hangs on an assumption: +0.44 if MINT keeps 35% of the funding, -0.25 if funding is paid in full. New places disagree.")
s("Q3-VALUE", 5, "Meets the numbers of class 2, but all its profit is FUND-MOMENTUM's. The value half loses -0.40 (0.16). Counting it would count one idea twice.")
N = {"S6-H1": "Audit: the money range ends below zero, and no version of the surprise drifts the way the idea says.", "S6-H3": "Audit: both books lose (together -0.56 of reward for risk, error 0.14). The two forecast links disagree with each other.", "DIR-H8": "True for next-day use only.", "NEWS-DIR": "True for next-day use only, for calls made from headlines.",
 "FOLLOW-R2": "With MINT's veto. The exit itself was not shown to be bad (+0.12% a trade, error 0.08).", "FOLLOW-R5": "With MINT's veto. The exit itself was not shown to be bad (+0.11% a trade, error 0.09).", "LAT-SPEED": "This tested waiting around releases, not the value of seeing news sooner.", "VV-AVG": "On Bitcoin and gold themselves the average was slightly better (+0.008, error 0.005), far too little to pay.",
 "S6-H5": "Audit: weaker in the rebuild (+0.0019, error 0.0012), mostly Treasury futures. No use for Bitcoin shown, and no profit.", "VV-FULL": "Audit: confirmed on 12 of 12 markets. It is the share fear index that helps. No use for Bitcoin shown, and no profit."}
O = {"class": C, "notes": N, "own": {"CARRY-K1K4": {"eq_pp": .17, "se": .1, "lo": .0, "hi": .33, "x2cost_pp": .08}}, "own_why": {"CARRY-K1K4": "Audit: +0.17 against MINT as recorded, not +0.30, after bad fills and 5% missed orders; +0.08 if bad fills are three times worse (shown as the doubled-cost figure). The error of 0.10 is our cautious guess, because the doubt is about fees and fills, not price history."}}
json.dump(O, open(f"{H}/overrides.json", "w"), indent=1)
