"""Kraken: all forms on single trades, chain by chain of neighbouring days. usage: runk.py [nodead]"""
import sys,glob
from eng import *
def chains(days):
    d=sorted(days);out=[[d[0]]]
    for a in d[1:]: out[-1].append(a) if (pd.Timestamp(a)-pd.Timestamp(out[-1][-1])).days<=1 and a[:7]==out[-1][-1][:7] else out.append([a])
    return out
U=json.load(open('../out/universe.json'));NM=json.load(open('../out/names.json'));J=json.load(open('../out/days.json'));BL=pd.read_parquet(D+'blocks.parquet')
def load(ch):
    m=ch[0][:7];K=U[m];b0=int(pd.Timestamp(ch[0]).value//10**9//60)-200;T=1440*((pd.Timestamp(ch[-1])-pd.Timestamp(ch[0])).days+1)+800
    x=pd.concat([pd.read_parquet(D+f't/{d}.parquet').astype({'k':str}) for d in ch]).drop_duplicates(['k','id','t','p','q']);x['s']=x.t-b0*60.;x=x[(x.s>=0)&(x.s<T*60)].sort_values(['k','s','id'],kind='stable');X=[]
    for k in K: y=x[x.k==k];X.append((y.s.values,y.p.values,y.q.values,y.sell.values))
    g=np.zeros(T,bool)
    hv=np.zeros((len(K),T),bool)
    for d in ch: g[np.array(J['gate'][d])-b0]=1
    for r in BL[BL.day.isin(ch)&((BL.dip<=-.04)|BL.dip.isna())].itertuples(): hv[r.r,r.a-b0:r.b-b0+7]=1
    return m,K,b0,T,X,g,hv
_z={}
def screen(m,K,b0,T):
    if m not in _z: _z.clear();_z[m]=bin_month(m,[bin_name(NM[k],m) for k in K])
    Z,z0,src=_z[m];d=downscreen(Z);o=np.zeros((len(K),T),bool);a=b0-z0;hi=min(a+T,d.shape[1]);o[:,max(0,-a):hi-a]=d[:,max(0,a):hi];Y=np.full((len(K),T,5),np.nan,'f4');Y[:,max(0,-a):hi-a]=Z[:,max(0,a):hi];return o,src,Bars(Y,b0)
def dead_table(ch,X,K,g,b0):
    t=X[[i for i,k in enumerate(K) if NM[k]=='XBT/USD'][0]][0];v=np.zeros(len(g),bool);v[np.unique((t//60).astype(int))]=1;r=[]
    for d in ch:
        q=np.array(J['gate'][d])-b0;w=BL[BL.day==d];ok=np.zeros(len(g),bool)
        for a,b,z in zip(w.groupby('block').a.first(),w.groupby('block').b.first(),w.groupby('block').dip.apply(lambda y:((y<=-.04)|y.isna()).any())):
            if z or v[a-b0-1:b-b0+7].any(): ok[a-b0:b-b0+1]=1   # minutes for which Bitcoin was asked
        allg=len(q);q=q[ok[q]]
        if not len(q): continue
        n=~v[q];run=0;best=0
        for a,b in zip(q,n):
            run=run+1 if b else 0;best=max(best,run)
        r.append(dict(day=d,gate=len(q),all_gate=allg,dead=int(n.sum()),longest=best,trades=int(((t>=q.min()*60)&(t<q.max()*60+60)).sum()),mins=[int(z)+b0 for z in q[n]]))
    return r
if __name__=='__main__':
    use='nodead' not in sys.argv;R=[];DT=[];have=[d for d in J['order'] if os.path.exists(D+f't/{d}.parquet')]
    for ch in chains(have):
        m,K,b0,T,X,g,hv=load(ch);ib=[i for i,k in enumerate(K) if NM[k]=='XBT/USD'];dn,src,ob=screen(m,K,b0,T);tp=Trades(X,T,b0,X[ib[0]][0],use,hv,ob);DT+=dead_table(ch,X,K,g,b0)
        for r in run(tp,g,dn):
            r.update(k=K[r['i']],ws=NM[K[r['i']]],b0=b0,tf=b0*60+r['te'],t=b0+r['m'],bin=src[r['i']],chain=ch[0]);t,p,q,a=X[r['i']];r['later']=int((t>r['te']).sum());last=t[-1];r['tape_end']=float(last/60-r['m']);R.append(r)
        print(ch[0],len(ch),len(R),flush=True)
    r=pd.DataFrame(R);r['date']=pd.to_datetime(r.tf,unit='s').dt.floor('D');r['raw']=r.px/r.e-1;r.to_parquet(D+('fills_nodead' if not use else 'fills')+'.parquet')
    if use: json.dump(DT,open('../out/dead.json','w'))
    print(len(have),'days',r.groupby('form').agg(n=('raw','size'),raw=('raw','mean')))
