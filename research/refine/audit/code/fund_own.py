"""Low funding rule, own program from the words of final/REPORT.md part 3: each day add (funding - T-bill - .7)/365; leave when the sum is .5 below its best since the last switch, return when .5 above its lowest."""
import pandas as pd,numpy as np,json
O='/home/user/mint/research/refine/audit/out/'; Z=pd.Timestamp('2025-07-01'); PAIR=.375
def state(gap):
    on=True; s=ref=0.; o=[]
    for g in gap:
        o.append(on)
        if g!=g: continue
        s+=g/365; ref=max(ref,s) if on else min(ref,s)
        if on and s<ref-.5 or not on and s>ref+.5: on=not on; ref=s
    return np.array(o,bool)
def saved(f,t,fee): g=f-t-.7; on=state(g); sw=np.r_[0,np.abs(np.diff(on.astype(int)))]; return np.where(on,0,-np.nan_to_num(g)/365)-sw*fee,on,sw
J={}
for lv,m,claim in((-5,3,(-.9,.5)),(-5,6,(-1.9,1.4)),(-5,12,(-3.8,3.3)),(-12,3,(-1.6,1.1)),(-12,6,(-3.2,2.7)),(-12,12,(-6.4,5.9)),(0,3,(-.5,0)),(0,6,(-.9,.5)),(0,12,(-1.9,1.4)),(2,36,(-3.4,2.9)),(3,36,(-2.3,1.8)),(4,36,(-1.1,.7))):
    k=round(m*365/12); f=np.r_[np.full(200,8.),np.full(k,float(lv)),np.full(365,8.)]; s,on,sw=saved(f,np.full(len(f),4.3),.12); J[f'path {lv}% {m} months']=dict(always_on=round(PAIR*k*(lv-5.)/365,2),saves=round(PAIR*s[200:].sum(),2),claim=claim)
T=pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0]; T=pd.to_numeric(T,errors='coerce').dropna(); T=T[T.index<Z]; day=pd.date_range('2020-01-01','2025-06-30'); T=T.reindex(T.index.union(day)).ffill().reindex(day)
d=pd.read_parquet('/tmp/e8/raw/income/funding.parquet'); d['day']=pd.to_datetime(d.t,unit='s').dt.floor('D'); d=d[d.day<Z]; assert d.day.max()<Z
first=d.groupby('s').t.min().sort_values(kind='stable').drop('BTCUSDT').index
def err(x,L=91,B=2000):
    g=np.random.default_rng(3); n=len(x); i=(g.integers(0,n,(B,n//L+1))[...,None]+np.arange(L))%n; return 365*float(np.nanmean(x[i.reshape(B,-1)[:,:n]],1).std())
def ser(s,end='2025-06-30'): f=d[d.s==s].groupby('day').f.sum()*36500; f=f[(f.index>='2020-01-01')&(f.index<=end)]; return f.reindex(pd.date_range(f.index[0],f.index[-1])).fillna(0.)
b=ser('BTCUSDT','2025-06-26')
for fee,cl in((.12,-.09),(.17,None),(.47,None)): s,on,sw=saved(b.values,T.reindex(b.index).values,fee); x=PAIR*s; J[f'Bitcoin simple, fee {fee}']=dict(a_year=round(365*x.mean(),3),error=round(err(x),3),switches=int(sw.sum()),out=[str(q.date()) for q in b.index[(sw>0)&~on]],worst_365=round(float(pd.Series(x).rolling(365).sum().min()),2),claim=cl)
for nm,co,cl in(('coins 1 to 30',first[:30],2.61),('coins 31 to 60',first[30:60],6.49)):
    M={}; 
    for c in co: f=ser(c); M[c]=pd.Series(saved(f.values,T.reindex(f.index).values,.12)[0],f.index)
    M=pd.DataFrame(M); a=M.mean(axis=1).reindex(day); per=M.mean()*365; J[nm]=dict(per_dollar_of_pair=round(365*float(a.mean()),2),error=round(err(a.values),2),better=int((per>0).sum()),middle_coin=round(float(per.median()),2),without_best_three=round(float(per.sort_values()[:-3].mean()),2),claim=cl)
json.dump(J,open(O+'fund_own.json','w'),indent=1); [print(k,v) for k,v in J.items()]
