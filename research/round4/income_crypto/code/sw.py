from t2 import *
from stake2 import S2,rate2
f16=fu.copy();f16['ts']=pd.to_datetime(f16.t,unit='s')
def sig(s,ix,reward,up=2.,dn=-2.,em=-.0030,w=.75):
    """state held from the close of day d: payments up to 16:00 of day d"""
    x=f16[f16.s==s+'USDT'].sort_values('ts').set_index('ts').f;x=x[x.index<=pd.Timestamp('2025-06-30 16:05')]
    k=[pd.Timestamp(d)+pd.Timedelta(hours=16,minutes=5) for d in ix];a=np.r_[0,np.cumsum(x.values)];g=lambda h:a[x.index.searchsorted(k)]-a[x.index.searchsorted([t-pd.Timedelta(hours=h) for t in k])]
    f7,f1=g(168)*36500/7,g(24);e=w*(f7+100*reward.values)-36500*c.reindex(ix).fillna(0).values;h=np.zeros(len(ix),bool);on=False
    for i in range(len(ix)):
        if on and(e[i]<dn or f1[i]<em): on=False
        elif not on and e[i]>up and f1[i]>=em: on=True
        h[i]=on
    return h
def switched(s,x,st,cost=.0015,mint=0.,**kw):
    h=sig(s,x.index,st,**kw);r=pd.Series(0.,x.index);cr=c.reindex(x.index).fillna(0);i=0;n=len(x);hold=np.zeros(n);sw=0
    while i<n-1:
        if not h[i]: r.iloc[i+1]=cr.iloc[i+1];i+=1;continue
        j=i+1
        while j<n-1 and h[j]: j+=1
        q,_,_=pair(x.iloc[i:j+1],st,cost=cost,mint=mint);v=q.values.copy();v[1]-=2*.75*cost;v[-1]-=2*.75*cost;r.iloc[i+1:j+1]=v[1:];hold[i+1:j+1]=1;sw+=1;i=j
    return r-cr,hold.mean(),sw
def group(coins,rt,half=1.,wait=0,**kw):
    o=[];I={}
    for s in coins:
        x=frame(s)
        if len(x)<wait+60: print('no data',s,len(x));continue
        x=x.iloc[wait:]['2022-01-01':]
        if len(x)<30: print('no data',s,len(x));continue
        st=pd.Series([half*rt(s,d.year) for d in x.index],x.index);r,h,k=switched(s,x,st,**kw);o.append(r.rename(s));I[s]=dict(days=len(x),held=round(float(h),2),switches=k,extra=round(36500*r.mean(),2),worst=round(100*r.min(),2))
    return pd.concat(o,axis=1),I
def show_(nm,A,I,R): m=A.mean(axis=1);R[nm]=stat(m)|dict(years={y:round(36500*m[str(y)].mean(),1) for y in range(2022,2026)});print(nm,{k:(round(v,3) if not isinstance(v,dict) else v) for k,v in R[nm].items()});return m
if __name__=='__main__':
    R={};k=sys.argv[1]
    if k=='design':
        for nm,kw in(('rule',{}),('half reward',dict(half=.5)),('no reward',dict(half=0.)),('double cost',dict(cost=.003)),('up1 dn-1',dict(up=1.,dn=-1.)),('up4 dn-4',dict(up=4.,dn=-4.)),('up2 dn-4',dict(dn=-4.)),('up5 dn0',dict(up=5.,dn=0.)),('no emergency',dict(em=-9.))):
            A,I=group(list(S),rate,**kw);m=show_(nm,A,I,R)
            if nm=='rule': print(pd.DataFrame(I).T.to_string());R['coins']=I;show_('ETH+SOL',A[['ETH','SOL']],I,R);A.to_csv(O+'t2c2.csv')
    else:
        for nm,kw in[(n,dict(up=4.,dn=-4.)|k) for n,k in(('rule',{}),('half reward',dict(half=.5)),('no reward',dict(half=0.)),('double cost',dict(cost=.003)),('band 2',dict(up=2.,dn=-2.)),('always in',dict(up=-999.,dn=-9999.,em=-9.)))]:
            A,I=group(list(S2),rate2,wait=30,**kw);m=show_(nm,A,I,R)
            if nm=='rule': print(pd.DataFrame(I).T.to_string());R['coins']=I;A.to_csv(O+'t2c3.csv')
    json.dump(clean(R),open(OUT+f't2_{k}.json','w'),indent=1)
