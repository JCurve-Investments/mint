"""Shadow Clone: five rival ways to use the same weak daily news clue learn on practice worlds; the best is frozen and sits the exam in worlds of another maker, next to its rivals. Second question: trade every call or only the surest third."""
from common_out import *
Q = dict(h=1, halflife=2); O = {}
sc = lambda r: float(np.mean([r["results"][k]["gain"] for k in ("none", "weak", "fading", "misleading")]))
pr = {f: b.lab_clue(f, exam=False, **Q) for f in b.FORMATS}; best = max(pr, key=lambda f: sc(pr[f])); ex = {f: b.lab_clue(f, **Q) for f in b.FORMATS}
O["practice_score"] = {f: sc(r) for f, r in pr.items()}; O["chosen"] = best; O["exam_score"] = {f: sc(r) for f, r in ex.items()}; O["exam"] = {f: {k: r["results"][k]["gain"] for k in ("none", "weak", "moderate", "strong", "misleading", "fading")} for f, r in ex.items()}
O["surest_third"] = {str(a): {k: v["gain"] for k, v in b.lab_clue("direction", active=a, **Q)["results"].items()} for a in (1., .33)}
json.dump(b.clean(O), open(f"{R_}/clone.json", "w"), indent=1); print(json.dumps(b.clean(O)))
