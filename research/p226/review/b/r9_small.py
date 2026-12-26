"""Reviewer b: hindsight figure with sizes known at the time, ANT-GAP left out; kind of the uncut large overlays."""
import io,contextlib,json
src=open('/home/user/mint/research/p226/review/b/r7_more.py').read().split("Z0=Z.copy()")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
q=[c for c in pos if c!='ANT-GAP'];print('without ANT-GAP: full-history sizes',joint(q,Z),'expanding sizes',joint(q,ZC),'trailing',joint(q,ZT))
for c in ('TRENDFUND-BTC','BRK2-STABLE','HEADLINE-BALANCE','WORD-MODEL','STALE-NEWS','BIGWIN-BTC','RISK-SPLIT','TM-BANDIT','HYB1-INTONLY','SLOW-DRIFT','Q6-HIGH','DIR-H3','PLANNER-GOLD','POKER-TRUE'): print(c,'|',E[c]['test'][:330])
