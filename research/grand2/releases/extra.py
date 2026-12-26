"""Does the unrounded official figure explain the first minute better than the rounded one? Pooled fast-trade value; year-free drift."""
from design3 import *
A=arr('BTC'); O={}
g={}
for s in ('CPIAUCSL','CPILFESL'):
    a=pd.read_csv(P+f'alf/{s}.csv',parse_dates=['obs','vint']).sort_values('obs'); x=a.groupby('vint').val.apply(lambda v:(v.iloc[-1]/v.iloc[-2]-1)*100); x.index=x.index.strftime('%Y-%m-%d'); g[s]=x
n=e[e.name=='core_cpi'][['day','t','a','f']].merge(e[e.name=='cpi'][['day','a','f']],on='day',suffixes=('c','h')); n=n[n.t>='2021-01-01'].reset_index(drop=True); i=ix(n.t); f1=ret(A,i,-1,1)
R=.67*(n.ac-n.fc)+.33*(n.ah-n.fh); U=.67*(n.day.map(g['CPILFESL'])-n.fc)+.33*(n.day.map(g['CPIAUCSL'])-n.fh)
O['r2_rounded']=float(np.corrcoef(R,f1)[0,1]**2); O['r2_unrounded']=float(np.corrcoef(U,f1)[0,1]**2); X=np.c_[np.ones(len(n)),n.ac-n.fc,n.ah-n.fh]; b=np.linalg.lstsq(X,f1,rcond=None)[0]; O['bp_per_0.1_core']=float(b[1]/10); O['bp_per_0.1_headline']=float(b[2]/10); O['n']=len(n)
# extra information in the unrounded part, after the first minute
z=U-R; O['unrounded_part_to_next_hour']=[float(v) for v in slope(z,ret(A,i,1,60),n.t)]
S=json.load(open('out/seconds.json'))
for d in (1,2,5,10): 
    for lab in ('2020-22','2023-25'): 
        a=[S[f'BTC_{f}_{lab}_trade_{d}s'] for f in ('CPI','NFP')]; O[f'fast_{d}s_{lab}_points_a_year_at_12bp']=[float(sum((q[0]-12)*11 for q in a)/100),float((sum((q[1]*11)**2 for q in a))**.5/100)]
for f in ('CPI','NFP'):
    _,m=rows('BTC',f); m=m[m.t>='2021'].reset_index(drop=True); O[f'drift_2021on_{f}']=[float(v) for v in slope(m.s,ret(A,m.i,1,60),m.t)]
json.dump(O,open('out/extra.json','w'),indent=0); print(json.dumps(O,indent=0))
