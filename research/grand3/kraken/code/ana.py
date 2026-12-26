"""Main table, points a year, sizes, dead minutes, equal worst fall, venues. Reads the fill lists only."""
import json,os,sys,numpy as np,pandas as pd
from eng import D,FORMS
from stat3 import epi
J=json.load(open('../out/days.json'));days=sorted(d for d in J['gate'] if os.path.exists(D+f't/{d}.parquet'));YR=(pd.Timestamp('2025-06-30')-pd.Timestamp('2020-08-01')).days/365.25;O={'days':len(days),'years':YR};DS=set(days)
def on(r,S=DS):
    """day of the order; a fill after midnight belongs to its day only if that day is chosen"""
    return r[r.date.dt.strftime('%Y-%m-%d').isin(S)]
def share(r,size,part=1.): return np.minimum(1,r.below*part/size)
def dd(r,v,days=None):
    """worst fall by the minute of the summed account, realised and open"""
    x={};
    for t,p,w,n in zip(r.t.values,r.path.values,r.w.values,v): 
        pr=0.
        for k,c in enumerate(p): x[t+k]=x.get(t+k,0.)+w*c-pr;pr=w*c
        x[t+len(p)]=x.get(t+len(p),0.)+n-pr
    if not x: return 0.
    e=np.cumsum([x[k] for k in sorted(x)]);return 100*float((np.maximum.accumulate(np.r_[0,e])[1:]-e).max())
def rnd(d): return {k:round(float(v),4) for k,v in d.items()}
if __name__=='__main__':
    K=pd.read_parquet(D+'fills.parquet');B=pd.read_parquet(D+'fills_bin.parquet');C=pd.read_parquet(D+'fills_cb.parquet');Bs=on(B)
    print('days',len(days),'cut off exits',int(K.get('cut',pd.Series(0,index=K.index)).fillna(0).sum()),'no trades after',int((K.tape_end*1.<5).sum()))
    for f in FORMS:
        k=K[K.form==f].copy();b=B[B.form==f];bs=Bs[Bs.form==f];u=share(k,100.);o=dict(n=len(k),raw=100*k.raw.mean(),median=100*k.raw.median(),win=float((k.raw>.012).mean()),taker=float(k.taker.mean()),bin_n=len(bs),bin_raw=100*bs.raw.mean())
        for n,c in(('.85',.0085),('1.20',.012),('list',np.where(k.taker,.016,.012)),('zero',0.)):
            v=k.w*u*(k.raw-c);cb=c if np.isscalar(c) else .012;fac=(b.w*(b.raw-cb)).sum()/(bs.w*(bs.raw-cb)).sum();e=epi(k,v,days);o[n]=dict(rnd(e),factor=fac,floor=e['sum']/YR,points=e['sum']*fac/YR,points_se=e['se']*fac/YR,bin_sum=100*float((bs.w*(bs.raw-cb)).sum()),worst_fall=dd(k,v.values))
        v=k.w*u*(k.raw-.012);s=v.groupby(k.date.dt.year).sum()*100;o['years']=rnd({str(a):b for a,b in s.items()});ds=v.groupby(k.date.dt.strftime('%Y-%m-%d')).sum().sort_values(ascending=False)*100;o['best_days']=rnd(ds.head(5));o['worst_days']=rnd(ds.tail(3));o['coins']=rnd((v.groupby(k.ws).sum()*100).sort_values(ascending=False).head(6))
        o['sizes']={f'{z}':dict(all=float(share(k,z).mean()),tenth=float(share(k,z,.1).mean()),income120=100*float((k.w*share(k,z)*(k.raw-.012)).sum()),income120_tenth=100*float((k.w*share(k,z,.1)*(k.raw-.012)).sum()),exit_ok=float((k.exusd>=z).mean())) for z in(100,1000,10000)};o['median_below']=float(k.below.median());o['median_exit']=float(k.exusd.median());O[f]=o;print(f,json.dumps(o,indent=0,default=float).replace('\n',' '))
    # C less rivals, by episode
    P={f:K[K.form==f] for f in FORMS}
    for c in(.0085,.012):
        X=pd.concat([P['C'],P['R1']]);v=np.r_[(P['C'].w*share(P['C'],100)*(P['C'].raw-c)).values,-(P['R1'].w*share(P['R1'],100)*(P['R1'].raw-c)).values];O[f'C-R1 {c}']=rnd(epi(X,v,days));print('C-R1',c,O[f'C-R1 {c}'])
    nd=pd.read_parquet(D+'fills_nodead.parquet')
    for f in FORMS: z=nd[nd.form==f];O[f]['nodead120']=100*float((z.w*share(z,100)*(z.raw-.012)).sum());O[f]['standing']=int(P[f].standing.sum());print(f,'without the dead rule',len(z),O[f]['nodead120'],'fills on an order that could not be changed',O[f]['standing'])
    T=pd.DataFrame(json.load(open('../out/dead.json')));print(T[T.dead>0][['day','gate','dead','longest','trades']]);print('dead',T.dead.sum(),'of',T.gate.sum(),'days with',(T.dead>0).sum());O['dead']=dict(dead=int(T.dead.sum()),gate=int(T.gate.sum()),days={r.day:[int(r.dead),int(r.gate),int(r.longest)] for r in T[T.dead>0].itertuples()})
    json.dump(O,open('../out/main.json','w'),indent=1,default=float)
