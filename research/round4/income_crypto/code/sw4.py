"""cycle 4: contracts that stop trading, and liquidation inside the day"""
import t2
from t2 import *
import sw
def frame(s):
    a=P[P.s==s+'USDT'].set_index('date');b=C[C.s==s+'USDT'].set_index('date');x=pd.DataFrame(dict(pc=a.c,ph=a.h,sc=b.c,sl=b.l,pq=a.qv,sq=b.qv));x['f']=F.get(s+'USDT',pd.Series(dtype=float)).reindex(x.index);x=x.dropna();return x[(x.pq>0)&(x.sq>0)]
def pair(x,st,w=.75,cost=.0015,lo=.15,hi=.50,mint=0.,mm=.03,fee=.01):
    n=len(x);pc,ph,sc,f=x.pc.values,x.ph.values,x.sc.values,x.f.values;r=st.reindex(x.index).values/365;cr=c.reindex(x.index).fillna(0).values
    if lo==.15 and w<.75: lo,hi=.6*(1-w)/w,2*(1-w)/w
    u=w/sc[0];q=u;m=1-w-2*w*cost;out=np.zeros(n);prev=1.;k=0
    for i in range(1,n):
        P0=pc[i-1];pl=(m+q*P0)/(q*(1+mm))        # price at which margin equals the maintenance share
        if ph[i]>=pl:
            m+=-q*(pl-P0)-q*pl*fee;e=max(m,0)+u*sc[i]*(1-cost);out[i]=e/prev-1;return pd.Series(out,x.index),i,True
        m+=-q*(pc[i]-P0)+q*P0*f[i]+max(m,0)*cr[i]*mint;u*=1+r[i];e=u*sc[i]+m;ra=m/(q*pc[i])
        if ra<lo or ra>hi: un=w*e/sc[i];m-=cost*(abs(un-u)*sc[i]+abs(un-q)*pc[i]);m+=(u-un)*sc[i];u=un;q=un;k+=1
        elif u/q-1>.02: d=u-q;m+=d*sc[i]*(1-cost);u=q
        e=u*sc[i]+m;out[i]=e/prev-1;prev=e
    return pd.Series(out,x.index),k,False
def switched(s,x,st,cost=.0015,mint=0.,w=.75,**kw):
    h=sw.sig(s,x.index,st,w=w,**kw);r=pd.Series(0.,x.index);cr=c.reindex(x.index).fillna(0);i=0;n=len(x);hold=np.zeros(n);sn=0;liq=0
    while i<n-1:
        if not h[i]: r.iloc[i+1]=cr.iloc[i+1];i+=1;continue
        j=i+1
        while j<n-1 and h[j]: j+=1
        y,k,L=pair(x.iloc[i:j+1],st,cost=cost,mint=mint,w=w)
        if L: j=i+k;y=y.iloc[:k+1];liq+=1
        v=y.values.copy();v[1]-=2*w*cost
        if not L: v[-1]-=2*w*cost
        r.iloc[i+1:j+1]=v[1:];hold[i+1:j+1]=1;sn+=1;i=j
    return r-cr,hold.mean(),sn,liq
def group(coins,rt,half=1.,wait=0,**kw):
    o=[];I={}
    for s in coins:
        x=frame(s).iloc[wait:]['2022-01-01':]
        if len(x)<30: continue
        st=pd.Series([half*rt(s,d.year) for d in x.index],x.index);r,h,k,l=switched(s,x,st,**kw);o.append(r.rename(s));I[s]=dict(days=len(x),held=round(float(h),2),switches=k,liquidated=l,extra=round(36500*r.mean(),2),worst=round(100*r.min(),2))
    return pd.concat(o,axis=1,sort=True),I
if __name__=='__main__':
    from stake2 import S2,rate2
    R={};B=dict(up=4.,dn=-4.)
    for tag,cs,rt,wt in(('fresh',list(S2),rate2,30),('seen13',list(S),rate,0),('ETH+SOL',['ETH','SOL'],rate,0),('ETH',['ETH'],rate,0)):
        print('==',tag);R[tag]={}
        for nm,kw in(('rule',{}),('half reward',dict(half=.5)),('no reward',dict(half=0.)),('double cost',dict(cost=.003)),('band 2',dict(up=2.,dn=-2.)),('always in',dict(up=-999.,dn=-9999.,em=-9.)),('margin 40%',dict(w=.6)),('margin earns T-bills',dict(mint=1.))):
            A,I=group(cs,rt,wait=wt,**(B|kw));m=sw.show_(nm,A,I,R[tag])
            if nm=='rule':
                A.to_csv(O+f't2c4_{tag}.csv');R[tag]['coins']=I
                if tag in('fresh','seen13'): print(pd.DataFrame(I).T.to_string())
    json.dump(clean(R),open(OUT+'t2_corrected.json','w'),indent=1)
