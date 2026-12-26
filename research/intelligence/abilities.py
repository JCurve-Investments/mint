"""The nine learning abilities: measured value beside the pass mark fixed in STANDARD.md. Reads out/worlds.json; the mistake test is in tests/test_all.py."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); W = json.load(open(f"{HERE}/out/worlds.json"))
FOUND, PLANTED, BLAMED, TRADES = 298, 300, 0, 633          # printed by test_planted_mistakes_are_found_and_losses_are_not_blamed
p = lambda x: f"{100 * x:.0f}%"      # noqa: E731
n, d, g, t, h, m = W["nothing 0"] if "nothing 0" in W else W["nothing"], W["dies 30"], W["good 5"], W["turns 10"], W["honest"], W["market"]
false = 20 * max(n["false_dead"], W["halves 0"]["false_dead"])
hi = [x for x in h if x["said"] >= .75]; lo = [x for x in h if x["said"] < .25]
thin = sum(v["thin"] for k, v in W.items() if isinstance(v, dict) and "thin" in v)
R = [
    ("Learns from finished decisions", "a planted lesson worth 20 points a year of the book is in force after 5 years", "at least 60% of worlds", f"{p(W['planted 20']['on5'])}. A lesson worth 5 points: only {p(W['planted 5']['on10'])} after 10 years. Gold, 20 points: {p(W['gold planted 20']['on5'])} after 5 years, {p(W['gold planted 20']['on10'])} after 10", W["planted 20"]["on5"] >= .6),
    ("Tells mistakes from ordinary losses", "planted faults found; honest trades wrongly blamed", "at least 95%; at most 2%", f"{FOUND} of {PLANTED} found; {BLAMED} of {TRADES} blamed", FOUND >= .95 * PLANTED and BLAMED <= .02 * TRADES),
    ("Finds repeated success", "a situation that deserves more is in force after 10 years", "at least 60%", p(g["on10"]), g["on10"] >= .6),
    ("Notices that a strategy is dying", "warned within 4 years when it starts losing 30 points a year; false alarms in 20 years", "at least 80%; at most 1", f"{p(d['warned_in_4'])}; {false:.2f}. If it only stops earning: {p(W['dies 0']['warned_in_4'])} within 4 years", d["warned_in_4"] >= .8 and false <= 1),
    ("Notices a changed market", "a doubled swing is noticed within 30 days; false alarms a year", "at least 90%; at most 1", f"{p(m['noticed_in_30_days'])}, middle delay {m['middle_delay']:.0f} days; {m['false_storms_a_year']}", m["noticed_in_30_days"] >= .9 and m["false_storms_a_year"] <= 1),
    ("Confidence follows evidence", "lessons it calls 75% or more likely that are truly useful; the same under 25%", "at least 65%; at most 35%", f"{p(hi[0]['came'])} (said {p(hi[0]['said'])}); {p(lo[0]['came'])} (said {p(lo[0]['said'])})", hi[0]["came"] >= .65 and lo[0]["came"] <= .35),
    ("Refuses unreliable lessons", "worlds with nothing to learn: a lesson is confirmed; cost at equal swing", "at most 5%; at most 0.25 points", f"{p(n['any_confirmed'])}; {-n['even']:.2f} points a year of the book", n["any_confirmed"] <= .05 and -n["even"] <= .25),
    ("Undoes what stopped working", "a good lesson turns bad and is undone within 4 years", "at least 90%", f"{p(t['undone_in_4'])}. Gold: {p(W['gold turns 10']['undone_in_4'])}", t["undone_in_4"] >= .9),
    ("Knows that evidence is missing", "trials begun on under 100 days or 10 trades; a 1-point lesson is confirmed", "none; at most 5%", f"{thin:.0f}; {p(W['planted 1']['any_confirmed'])}", thin == 0 and W["planted 1"]["any_confirmed"] <= .05),
]
out = [dict(ability=a, measure=b, pass_mark=c, tested=v, verdict="passes in made-up worlds (Bitcoin)" if ok else "falls short") for a, b, c, v, ok in R]
json.dump(out, open(f"{HERE}/abilities.json", "w"), indent=1)
if __name__ == "__main__":
    for r in out: print(r["ability"], "|", r["pass_mark"], "|", r["tested"], "|", r["verdict"])
