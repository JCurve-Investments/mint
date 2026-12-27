"""Controls on seen data: fair world, planted effect, random-time purchases, one fill a contract, an independent plain-loop recount."""
from pick2 import line
from eng import *
rng=np.random.default_rng(7); b=pd.read_parquet(S+'base.parquet'); b=b[~b['cat'].astype(str).isin(['Crypto'])].copy(); R=[]
def world(f,shift,k=40):
    o=[]; c=pd.factorize(f.ticker.astype(str))[0]
    for _ in range(k):
        u=rng.random(c.max()+1)[c]; x=100*(u<(f.bid+shift)/100)-f.bid; m,s=se(x.values,np.ones(len(f)),f); o.append((m,m/s))
    o=np.array(o); return o[:,0].mean(),o[:,0].std(),(np.abs(o[:,1])>1.96).mean(),(o[:,1]>2.33).mean()
for nm,f in(('rule N',b),('bids 15 cents under, both sides',pd.read_parquet(S+'m_15_24.parquet'))):
    for sh in(0,2,5): m,s,q,p=world(f,sh); R.append(dict(control=f'{nm}: outcomes drawn at our price {sh:+d} cents',mean=m,sd=s,false_or_found_5pct=q,one_sided_1pct=p)); print(R[-1],flush=True)
# random time: NO bought at the next price a NO taker pays, at a random waiting hour of the same contracts (weather, economics, ... same cut-off)
X=[Data('design'),Data('late')]
O=[]
for x in X:
    A=x.A; ct,dated=cutoff(x.C.ticker.values); p=np.array(panel(A['py'],A['ts'],A['side'],A['st'],x.sb,x.sst,A['close'],ct,24*HR,A['ts'].max())); i=p[:,0].astype(int); F=100-np.maximum(p[:,2],p[:,3])
    k=dated[i]&(F>=41)&~x.C['cat'].isin(['Financials','Crypto']).values[i]; p=p[k];i=i[k];F=F[k]; print('contract-hours waited',len(p),'contracts',len(set(i)))
    s=rng.choice(len(p),min(150000,len(p)),replace=False)
    for j in s:
        c=i[j]; a,z=A['st'][c],A['st'][c+1]; q=a+np.searchsorted(A['ts'][a:z],p[j,1])
        while q<z and A['side'][q]: q+=1
        if q<z and A['ts'][q]<p[j,1]+HR: P=100-A['py'][q]; O.append((c,p[j,1],F[j],P,100*(not A['res'][c])-P,x.C.event[c],A['close'][c]//(24*HR),A['ts'][q]))
O=pd.DataFrame(O,columns='c h F P g event day t'.split()); O['per']=np.where(O.t<pd.Timestamp('2024-07-01').value//1000,'A',np.where(O.t<pd.Timestamp('2025-01-01').value//1000,'B','C'))
for q,z in O.groupby('per'): m,s=se(z.g,np.ones(len(z)),z); R.append(dict(control=f'NO bought as taker at a random waiting hour, {q}, before fee',mean=m,sd=s,n=len(z))); print(R[-1])
z=O[(O.P<=60)]; m,s=se(z.g,np.ones(len(z)),z); R.append(dict(control='same, price paid 60 or less (like our fills)',mean=m,sd=s,n=len(z))); print(R[-1])
pd.DataFrame(R).to_csv(H+'/out/controls.csv',index=False,float_format='%.3f')
# recount with plain loops for one series, from the joined tape
from collections import defaultdict
for w in('design','late'):
    t=cached(w); t=t[t.series.astype(str)=='HIGHNY'].sort_values('ts',kind='stable'); n=0;tot=0.
    for tk,z in t.groupby(t.ticker.astype(str)):
        c,_=cutoff([tk]); T=(z.ts.dt.as_unit('us').astype('int64')).tolist(); Y=[float(v) if y else 100-float(v) for v,y in zip(z.c,z.yes)]; sd=z.yes.tolist(); won=not(z.win.iloc[0]==z.yes.iloc[0]); cl_=z.close.iloc[0].value//1000 if z.close.dt.unit=='ns' else int(z.close.dt.as_unit('us').astype('int64').iloc[0])
        SW=[]                                    # (end time, price)
        for a in range(len(T)):
            if a and sd[a]==sd[a-1] and T[a]-T[a-1]<=1_000_000: SW[-1]=(T[a],Y[a])
            else: SW.append((T[a],Y[a]))
        done=set()
        for a in range(len(T)):
            h=T[a]//HR*HR
            if h in done or not sd[a] or T[a]<h+1_000_000 or T[a]>=cl_ or c[0]-h<-5*HR: continue
            pr=[p for e,p in SW if e<h]; 
            if not pr or max(e for e,p in SW if e<h)<h-24*HR: continue
            q=sorted(pr[-5:]); m=(q[len(q)//2]+q[(len(q)-1)//2])/2; f=100-max(m,pr[-1]); bid=np.floor(f-40+1e-6)
            if bid>=1 and 100-Y[a]<bid: done.add(h); n+=1; tot+=100*won-bid
    e=b[(b.series.astype(str)=='HIGHNY')&((b.per=='A') if w=='design' else (b.per!='A'))]; print(w,'HIGHNY loops:',n,round(tot/max(n,1),3),'engine:',len(e),round((e.g+e.fee).mean(),3))
