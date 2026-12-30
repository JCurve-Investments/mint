"""real quarters: what each specialist earned, by the condition of the SAME quarter (not knowable) and of the quarter BEFORE (knowable)"""
from spec import *; import real,cond,runw,pickle,sys
pd.set_option('display.width',260,'display.max_columns',40,'display.max_rows',300)
def go(W):
    R,w,V=allspecs(W); k=PPD[W['asset']]; q=W['p'][::k]; n=91 if W['asset']=='btc' else 63; t=cond.describe(q,n); N=runw.SP(W['asset']); sg=np.fmax(TGT[W['asset']],1e-9); X=np.log1p(np.clip(np.array([R[s] for s in N]),-.95,None)); 
    for s,x in zip(N,X): c=np.r_[0,np.cumsum(x)]; t[s]=[100*(c[min(a+n,len(c)-1)]-c[a])*YR[W['asset']]/n for a in t.a]; t[s+'_next']=t[s].shift(-1)
    return t
FUT=[m for m in open('/dev/stdin').read().split()] if False else None
if __name__=='__main__':
    tb=go(real.btc()); tg=go(real.gold()); y=real.panel(); P=[]
    ms=[m for m in y.m.unique() if '=F' in m or '=X' in m]; ms=[m for m in ms if m not in('GC=F','CL=F','ZT=F')]; print(len(ms),'other markets')
    for m,g in y[y.m.isin(ms)].groupby('m'):
        c=g.sort_values('date').set_index('date').c.dropna(); c=c[c>0]; r=c.pct_change().abs(); c=c[(r<.5)|r.isna()]; W=real.daily(c); t=go(W); t['m']=m; P.append(t)
    P=pd.concat(P); pickle.dump((tb,tg,P),open('/tmp/in/realmat.pkl','wb'))
    for n,t in(('Bitcoin 2016-2025',tb),('gold 2001-2025',tg),(f'{len(ms)} other futures and currencies',P)):
        N=[c for c in t.columns if c+'_next' in t.columns]; print('\n==',n,len(t),'quarters; log points a year; all:',t[N].mean().round(1).to_dict())
        for suf,lab in(('','same quarter'),('_next','quarter after')):
            O={}
            for d,l in cond.DIM.items():
                for i,nm in enumerate(l): g=t[t[d]==i]; O[d,nm]=[len(g),*g[[c+suf for c in N]].mean().values]
            print(lab); print(pd.DataFrame(O,index=['n',*N]).T.round(1).to_string())
