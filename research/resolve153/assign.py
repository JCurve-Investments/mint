"""Splits the 153 inconclusive entries over six specialist teams. usage: assign.py -> teams/<team>/assignment.json, out/master.csv"""
import csv, glob, json, os
H = os.path.dirname(os.path.abspath(__file__)); P = f"{H}/../p226"
T = dict(
 quant="TM-BTC1M REV1-STATE GOLD-MOM12 TM-BTCOTH REV1-TRAIL SCALE1-TIME SCALE1-PROOF BEHIND-HALF SLOW-DRIFT Q2-JUMP Q5-FROG Q6-HIGH Q3-VALUE FUND-MOMENTUM GOLD-REV GOLD-DIPS COIN-DIPS MATCHED-YEARTREND DIP-HEDGE TECH-ACCOUNT MONTH-TURN HYBD-PREM S6-H3 MI1-D5 WAIT-BTC GOLD-CALM BUSY-MOVES",
 micro="FUNDING-PARK CARRY-K1K4 CARRY-K5 CARRY-K8 CARRY-K2 TM-CARRY FG-XFUND LIQUIDATION MI1-CAUSE-FORCED MI1-LEAD-FALLS MI1-LEAD-5SIGMA MI1-CAUSE-GOLDVOL S3-SHOCK S3-SPEED JUMPS S1-STATE ORDERS-PATIENT LAT-SPEED LEVERAGED-FUNDS BRK-WKND BYAKUGAN DIR-H3 FG-BTCFLOW S4-DERISK OPT-DIR",
 news="LIVE-A LIVE-B LIVE-C LIVE-D FOLLOW-0 FOLLOW-R2 FOLLOW-R3 FOLLOW-R4 FOLLOW-R5 GATES NEWS-FADE71 NEWS-RULES NEWS-AI NEWS-LIB NEWS-DIR C65 READER-R2 STALE-NEWS HEADLINE-BALANCE WORD-MODEL S2-NEWSMKT S6-H1 S6-H7 S5-KALSHI CAUSAL V2-D1 DIR-H7 C5-NEWS MAG-NEWS",
 info="HASH ADDRESSES GBTC-MOOD LIQUIDITY-BTC BRK2-STABLE FG-DISP FG-GOLDPREM GOLD-COT BTC-STOCKS TRENDFUND-GOLD MARKETS1-COMPANY ANT-TRADE ANT-WIDTH VIEWS-BTC DIR-H2 SHARES-BTC GOLD-MACRO TM-GOLDFAC GOLD-G7 BIGWIN-COINS REV2-FEAT WARNING-GOLD DIR-H8",
 risk="DEAR-OPTIONS VO-SELL MI1-D4 MI1-D6 VIX-ROLL POKER-BTC POKER-TRUE ANT-AFTER MAG-POST MAG-EVENT HYBD-TYPE V2-M S6-H5 VV-FLOW VV-AVG VV-NEWS VO-EWMA VV-FULL MI1-E-REGIME MI1-E-CONF MI1-E-LEARN RISK-SPLIT SWITCH TM-BANDIT",
 learn="CLONES-FOUR Q7-EXPERTS DIR-H6 DIR-H10 V2-SIGNALS FULLMODEL-GOLD FULLMODEL-BTC GOLD-LEARN ENGINE HYB1-REGIME HYB1-INTONLY TRANSFER-BTC TRANSFER-ADAPT C5-DIPS MI1-A-GOLD MI1-E-OTHERS MI1-E-DIST PLANNER-BTC S6-H8 V2-LEARN U3-LEARN TM-RLS U-MIND S2-CLUES REV1-SIZE")
V = {r["code"]: r for r in json.load(open(f"{P}/out/verdicts.json"))["rows"]}; E = {}
for f in glob.glob(f"{P}/teams/*/entries/*.json"): e = json.load(open(f)); E[e["code"]] = e | dict(p226_file=os.path.relpath(f, f"{H}/../.."))
want = {c for c, r in V.items() if r["zone"][0] == "5"}; got = [c for s in T.values() for c in s.split()]
assert len(got) == len(set(got)) == 153 and set(got) == want, (sorted(want - set(got)), sorted(set(got) - want), len(got))
if __name__ == "__main__":
    os.makedirs(f"{H}/out", exist_ok=True)
    with open(f"{H}/out/master.csv", "w") as f:
        w = csv.writer(f); w.writerow(["code", "team", "p226_team", "family", "idea"])
        for t, s in T.items():
            os.makedirs(f"{H}/teams/{t}", exist_ok=True); A = []
            for c in s.split():
                v = V[c]; w.writerow([c, t, v["team"], v["family"], v["idea"]]); A.append(dict(code=c, idea=v["idea"], family=v["family"], p226_team=v["team"], p226_gain=v["gain"], p226_se=v["se"], p226_lo=v["lo"], p226_hi=v["hi"], p226_doubled_cost=v["x2"], p226_note=v["note"], p226_entry=E[c]))
            json.dump(A, open(f"{H}/teams/{t}/assignment.json", "w"), indent=1); print(t, len(A))
