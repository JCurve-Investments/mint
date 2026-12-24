"""python3 lab_run.py <team> [NAME ...]: scores teams/<team>/cands.py CANDS on every condition and writes teams/lab/results/<team>.json. Run from /tmp/work/lab."""
import sys, importlib.util; sys.path.insert(0, "/home/user/mint/research/dd/teams/lab")
import lab; from lab import *
def line(n, o):
    a = o["all ten"]; e = o["11 no edge"]; C = [c for c in o if c[:2] not in ("0 ", "11") and c not in ("all ten", "seconds")]; w = min(C, key=lambda c: o[c]["d2_rpf"] / max(o[c]["d2_rpf_se"], 1e-9))
    print(f"{n:16s} registered rpf {a['d_rpf']:+.3f} ({a['d_rpf_se']:.3f}), pts {a['equal_vol_pts']:+.2f} ({a['equal_vol_se']:.2f}), harmful {a['harmful']} | against smaller holdings rpf {a['d2_rpf']:+.3f} ({a['d2_rpf_se']:.3f}), pts {a['ev2_pts']:+.2f} ({a['ev2_se']:.2f}), harmful {a['harmful_2']} {a['clearly_worse_in_2']}; weakest {w} {o[w]['d2_rpf']:+.3f} ({o[w]['d2_rpf_se']:.3f}); no-edge over cash {e['over_cash'][0]:+.2f} ({e['over_cash'][1]:.2f}); {o['seconds']:.0f}s", flush=True)
if __name__ == "__main__":
    team = sys.argv[1]; d = f"{dd.HERE}/teams/{team}"; sys.path.insert(0, d); s = importlib.util.spec_from_file_location(f"cands_{team}", f"{d}/cands.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); f = f"{HERE_LAB}/results/{team}.json"; os.makedirs(os.path.dirname(f), exist_ok=True); O = json.load(open(f)) if os.path.exists(f) and len(sys.argv) > 2 else {}
    for n, fn in m.CANDS.items():
        if len(sys.argv) > 2 and n not in sys.argv[2:]: continue
        try: o = score(fn); O[n] = clean(o); line(n, o)
        except Exception as e: O[n] = dict(error=repr(e)); print(n, "FAILED", repr(e), flush=True)
        json.dump(O, open(f, "w"), indent=1)
