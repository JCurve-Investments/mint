"""Task 1: open entries of the 338-idea ledger grouped by economic mechanism. No prices read."""
import pandas as pd,json
d=pd.read_excel('/mnt/project-files/road_to_ideal/MINT_idea_ledger.xlsx',sheet_name='All 338 entries')
o=d[d['Status today'].isin(['Awaiting evidence','Small positive, unproven','Test corrected, cannot tell','Supported cost saving','Small positive on paper, leans no'])]
G={'Reading news or attention faster or better':'LIVE-A LIVE-B LIVE-D NEWS-AI C65 FOLLOW-R4 FOLLOW-R3 S6-GDELT READER-R1 READER-R2 READER-VETO NEWS1-GOLD FRESH-NEWS NEWS-BURST NEWS-PROB V2-NEWSWARN MI1-CAUSE-INFO LAT-DAILY',
'Scheduled releases and calendar flows':'ANT-NOWCAST ANT-GAP V2-PREFED V2-MONTHEND BRK-MONTH',
'Trend: other rules, markets, filters':'TM-BTCOTH SLOW-DRIFT Q1-RULES Q5-FROG Q6-HIGH MARKETS1-TIDE BREADTH1 MI1-D5 DIR-H1 S2-FLAT TWO-STATE C5-VOL BRK-1700 TM-BTCFAC COIN-MOMENTUM PLANNER-GOLD',
'Carry and hedged income':'PAXG-CARRY CARRY-K2 CARRY-K5 FG-XFUND FUNDING-PARK CARRY-K6 CARRY-K7 Q8-CARRY Q3-VALUE',
'Options as income or signal':'OPT-GEXVOL OPT-DIR OPT-PIN VO-SELL VO-GOLDOPT POKER-TRUE VIX-ROLL HAKI-DIR MI1-D1 MI1-D2 V2-V3 HYB2-OPTIN',
'Flows and positions of others':'TRENDFUND-BTC CAUSES-COINS HYBD-CRASH LIQUIDATION BRK2-NETFLOW BRK2-CBPREM',
'Learners and combinations of clues':'SIM1-LEARNER CLONE1 CLONE2S-TEN LIVE-LEARNER DEADCLUE C5-COMBINED TM-LEARN HYB1-STACK MI1-A-BTC P123 BIGWIN-GOLD BIGWIN-BTC',
'Sizing, stops, exits, dips, costs':'BE-STOP EXITS SCALE2 SCALE3 RISK-SPLIT MI1-E-CONF SPIKE-CUT WARNING-CUT WARNING-BTC V2-V4V5 BTC-DIPS INDEX-DIPS ORDERS-PATIENT'}
m={c:g for g,s in G.items() for c in s.split()}
left=[c for c in o.Code if c not in m]; print('unassigned',left,'extra',[c for c in m if c not in set(o.Code)])
r={}
for g in G:
    x=o[o.Code.map(m)==g]; e=pd.to_numeric(x.iloc[:,9],errors='coerce'); s=pd.to_numeric(x.iloc[:,10].astype(str).str.extract(r'([\d.]+)')[0],errors='coerce'); t=e/s
    r[g]=dict(n=len(x),measured=int(e.notna().sum()),above_zero=int((e>0).sum()),median=None if e.isna().all() else round(float(e.median()),2),best=None if t.isna().all() else x.Code[t.idxmax()],best_t=None if t.isna().all() else round(float(t.max()),2))
print(json.dumps(r,indent=0),len(o)); json.dump(r,open('out/ledger_groups.json','w'),indent=1)
