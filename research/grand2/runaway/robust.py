"""The candidate (NO bid 40 cents under the lower of median and last price, hourly, until 18 UTC of the day in the name) under other settings, exits, and what a cancelling exchange leaves."""
from pick2 import line,YR
from eng import *
X=[Data('design'),Data('late')]
def get(D=40,sh=False,cut=-5,**k):
    k=dict(dict(mn=True,look=24),**k); f=pd.concat([x.fills(D,sh,**k) for x in X],ignore_index=True); f=f[f['cat'].astype(str)!='Financials']
    for c in('event','cat','series','ticker'): f[c]=f[c].astype(str).astype('category')
    f=early(f); return f[(f.Y==0)&f.dated&(f.tocut>=cut)].copy()
if __name__=='__main__':
    R=[]
    for nm,k in {'base':{},'order placed 60 s later':dict(lat=60),'median only':dict(mn=False),'last price only':dict(nmed=1),'median of 9':dict(nmed=9),'every 10 min':dict(step=600),'every minute':dict(step=60),'every 3 hours':dict(step=10800),'every 6 hours':dict(step=21600)}.items():
        f=get(**k); 
        if nm=='base': b=f; b.to_parquet(S+'base.parquet')
        R.append(line(f,what=nm))
    for nm,k in {'fills over 50 from last cancelled':b['last']-b.beyond<=50,'fills over 40 cancelled':b['last']-b.beyond<=40,'our price over 50 from last cancelled':b['last']-b.bid<=50,'our price over 40 cancelled':b['last']-b.bid<=40,'our price over 30 cancelled':b['last']-b.bid<=30,'first fill a contract':~b.sort_values('t').duplicated('ticker'),'first fill an event':~b.sort_values('t').duplicated('event')}.items():
        k=k.reindex(b.index); R.append(line(b[k],what=nm))
    for nm,e in {'exit at next trade as taker':'gt','resting offer half way':'gh','resting offer at fair':'gm'}.items():
        z=b.copy(); z['gs']=z.gs-z.g+z[e]; z['g']=z[e]; R.append(line(z,what=nm))
    R=pd.DataFrame(R); R.to_csv(H+'/out/robust.csv',index=False,float_format='%.3f')
    print(R[['what']+[c+p for p in 'ABC' for c in('n','ev','g','t','w100','t100','usd100','usd300','str')]].round(1).to_string(index=False))
    for by in('cat','hod','wk'):
        b['hod']=(b.h//HR%24); b['wk']=b.fdate.dt.to_period('Q').astype(str); print(table(b,by,minn=20).round(1).to_string(index=False))
    b['worst']=0
    e=b.assign(u=b.g*np.minimum(b['size'],100)/100).groupby('event',observed=True).u.sum().sort_values(); print(e.head(4),e.tail(4), e.sum())
