import sys,os,warnings; warnings.filterwarnings('ignore'); sys.path[:0]=['/home/user/mint/research/next1/practical']
from pool import *
O,Q=load(); k=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['m','kind']).drop_duplicates('m').set_index('m').kind.astype(str)
OUT={'GLD','GC=F','IAU','SI=F','SLV','GDX','GDXJ','SGOL','NEM','GOLD','AEM','FNV','WPM','UGL'}
print(k[[m for m in O if m not in OUT]].value_counts().to_dict(),len(Q))
def arms(s,ppy,kind,N):
    x,r,h=trend(s.values.astype(float),s.index,ppy,kind); on=h>1e-6; st=on&~np.r_[False,on[:-1]]; sp=np.cumsum(st)*on; first=np.maximum.accumulate(np.where(st,np.arange(len(h)),0)); age=np.where(on,np.arange(len(h))-first+1,0)
    n0=int(ppy); a=x.copy(); b=x*np.where(on&(age<=N),.5,1); c=x*np.where(on&(age>N)&(age<=2*N),.5,1); f=pd.DataFrame(dict(a=a,b=b,c=c,s=sp),index=s.index).iloc[n0:]
    if f.a.std()==0 or f.s.nunique()<4: return None
    for z in 'bc': f[z]*=f.a.std()/f[z].std()
    return f
def summ(S,kind,N,T,lab):
    Y=[];LL=[];TP=[]
    for m,(s,ppy) in S.items():
        f=arms(s,ppy,kind,N)
        if f is None: continue
        q=f[f.s>0]; g=q.groupby('s')[['a','b','c']].sum(); bad=g.index[g.a<0]; top=g.a.nlargest(T).index; y=f.index.year; w=f.groupby(y)[['a','b','c']].sum(); fl=q[q.s.isin(bad)].groupby(q[q.s.isin(bad)].index.year)[['a','b','c']].sum().reindex(w.index).fillna(0); Y.append(pd.concat([w,fl.add_prefix('f'),pd.Series(1,w.index,name='n')],axis=1)); TP.append(g.loc[top].clip(lower=None).sum())
    A=sum(z.reindex(range(1985,2026)).fillna(0) for z in Y); A=A[A.n>0]; TP=pd.DataFrame(TP); n=A.n.sum(); R={}
    for z in 'bc':
        d=A[z]-A.a; e=(d-A.n*d.sum()/n); se=np.sqrt((e**2).sum())/n*np.sqrt(len(A)/(len(A)-1)); cut=1-A['f'+z].sum()/A.fa.sum(); J=[1-(A['f'+z].sum()-A['f'+z][i])/(A.fa.sum()-A.fa[i]) for i in A.index]; J=np.array(J); sc=np.sqrt((len(J)-1)/len(J)*((J-J.mean())**2).sum())
        R[z]=(round(d.sum()/n,4),round(se,4),round(cut,3),round(sc,3),round(TP[z].sum()/TP.a.sum(),3))
    print(f'{lab:32s} markets {len(Y):3d} base {A.a.sum()/n:.3f} false loss {A.fa.sum()/n:.3f} | days 1-{N}: change {R["b"][0]} ({R["b"][1]}), false loss saved {R["b"][2]} ({R["b"][3]}), best kept {R["b"][4]} | control {R["c"]}'); return A
sel=lambda f:{m:v for m,v in O.items() if m not in OUT and f(k.get(m,''))}
for kind in 'gb':
    summ(sel(lambda q:q!='share'),kind,14,10,kind+' yahoo not shares'); summ(sel(lambda q:q=='share'),kind,14,10,kind+' yahoo shares')
    for q in sorted(set(k)-{'share'}): 
        s=sel(lambda z:z==q); 
        if len(s)>4: summ(s,kind,14,10,f'{kind}   {q}')
    summ({m:v for m,v in Q.items() if not m.startswith('BTC')},kind,20,5,kind+' coins')
    for m,S,n in(('GC=F',O,14),('GLD',O,14),('BTC_long',Q,20)):
        if m in S: summ({m:S[m]},kind,n,10,f'{kind}   SEEN {m}')
