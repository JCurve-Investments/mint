"""Daily returns of the strongest form of this folder. usage: python3 years_mint.py [bitcoin share] [gold share] [out.csv]   (default .23 .41)
Monthly reset on day 1; the halves follow fused MINT's own rules (engines/spec.py, E1); the rest and all idle money in T-bills. Prints both the usual order hours (00,06,12,18 UTC) and the mean of all 24 hours. Data end 30 June 2025."""
import sys; from real_test import *
a,b=(float(x) for x in(sys.argv[1:3] if len(sys.argv)>2 else('.23','.41'))); f=sys.argv[3] if len(sys.argv)>3 else 'daily_split.csv'
D=pd.DataFrame({f'phase{h}':account(load(phase(h)),dict(btc=a,gold=b),1) for h in range(6)}); D.insert(0,'usual_hours',D.phase0); D['mean_all_hours']=D[[f'phase{h}' for h in range(6)]].mean(axis=1); D.to_csv(f,float_format='%.8f',index_label='date')
tb=load().tb
for c in('usual_hours','mean_all_hours'):
    for s in('2015-10-01','2020-01-01'): m=meas(D[c][s:],tb[s:]); print(c,s,{k:round(float(m[k]),1) for k in('ret','fall','lost12','worst12')})
