"""Who trades through the bids, and what happens next. Kalshi (all opened blocks from July 2024) and Polymarket half A. Descriptive."""
import numpy as np,pandas as pd,json,sys
from numba import njit
import eng
RUN=eng.MY
@njit
def around(fi,ft,lim,g,ts,p,n,y,st):
    """per fill: size of the order that reached us (same side, one second), prints in it, its first and last price, one-second-earlier price, size within 5 s and 60 s after on same side,
    seconds until a print 20 cents under the peak, and until half the jump is undone; opposite-side volume in the next 60 s; prints in the 10 min before"""
    m=len(fi);O=np.full((m,14),np.nan)
    for q in range(m):
        a,b=st[fi[q]],st[fi[q]+1];x=a+np.searchsorted(ts[a:b],ft[q]-1e-6)
        while x<b and not (y[x] and p[x]>lim[q]+1e-9): x+=1
        if x>=b: continue
        i=x
        while i>a and y[i-1] and ts[i]-ts[i-1]<=1.: i-=1
        e=x
        while e+1<b and y[e+1] and ts[e+1]-ts[e]<=1.: e+=1
        pre=p[i-1] if i>a else np.nan;O[q,0]=n[i:e+1].sum();O[q,1]=e-i+1;O[q,2]=p[i];pk=p[i:e+1].max();O[q,3]=pk;O[q,4]=pre
        v5=0.;v60=0.;op=0.;j=e+1;tb=np.nan;th=np.nan
        while j<b and ts[j]<ts[x]+86400:
            d=ts[j]-ts[x]
            if d<60:
                if y[j]:
                    if d<5: v5+=n[j]
                    v60+=n[j]
                else: op+=n[j]
            if np.isnan(tb) and p[j]<=pk-20: tb=d
            if np.isnan(th) and p[j]<=(pk+pre)/2: th=d
            j+=1
        O[q,5]=v5;O[q,6]=v60;O[q,7]=op;O[q,8]=tb;O[q,9]=th
        j=i-1;c=0;u=0.
        while j>=a and ts[j]>ts[x]-600: c+=1;u+=n[j];j-=1
        O[q,10]=c;O[q,11]=u;O[q,12]=ts[i]-ts[i-1] if i>a else np.nan;O[q,13]=x
    return O
CA='ord prints p0 peak pre0 v5 v60 opp60 back20 backhalf c10 u10 quiet ix'.split()
def feat(f,T):
    g,ts,p,n,y=T[:5];K=int(g.max())+1;st=np.searchsorted(g,np.arange(K+1));A=pd.DataFrame(around(f.g.astype('i8').values,f.t0.values,100-f.bid.values,g,ts,p,n,y,st),columns=CA,index=f.index);return pd.concat([f,A],axis=1)
def tab(f,by,lab):
    R=[]
    for k,r in f.groupby(by,observed=True):
        if len(r)<15: continue
        a=eng.two(r);b=eng.two(r,r.s);jump=(r.px-r.pre0);supp=((100*r.v-r.pre0)*1.).mean()/jump.mean()
        R.append({'by':lab,'group':str(k),'n':len(r),'cents':round(a[0],1),'se':round(a[1],1),'size':round(b[0],1),'size_se':round(b[1],1),'usd':round((r.s*r.pnl).sum()/100),'news_share':round(supp,2),'back20_5min':round((r.back20<300).mean(),2),'med_order':round(r.ord.median(),0)})
    return R
def tables(f,ven):
    f['hour']=pd.cut(f.t.dt.hour,[-1,4,8,12,16,20,24],labels=['0-4','5-8','9-12','13-16','17-20','21-23']);f['ordb']=pd.cut(f.ord,[0,10,50,200,1000,1e9],labels=['to 10','10-50','50-200','200-1000','over 1000'])
    f['onesweep']=np.where(f.v60+f.ord<=1.2*f.ord,'one order, no more in the minute',np.where(f.v60>f.ord,'more buying than the first order','some more'));f['jumpb']=pd.cut(f.px-f.pre0,[-1,10,20,35,50,100],labels=['crept, under 10','10-20','20-35','35-50','over 50'])
    f['backb']=pd.cut(f.back20.fillna(1e9),[-1,10,60,300,3600,86400,1e10],labels=['10 s','1 min','5 min','1 h','1 day','never']);f['quietb']=pd.cut(f.quiet/60,[-1,1,10,60,1e9],labels=['1 min','10 min','1 h','longer'])
    f['toend']=pd.cut((f.nday.astype('datetime64[s]').astype('i8')+64800-f.t0)/3600,[-1,3,8,24,72,1e9],labels=['3h','8h','24h','72h','more']);R=[]
    for c,l in(('ordb','size of the order'),('onesweep','one or many'),('jumpb','jump from the print before'),('backb','first print 20 under the peak after'),('hour','hour UTC'),('quietb','time since the print before'),('toend','to the end')): R+=tab(f,c,l)
    return pd.DataFrame(R)
if __name__=='__main__':
    T,inv=eng.tape();F,nb=eng.run(*T,18,40.,5,24.,0.,False);f=eng.finish(F,inv,T[5]);f['nday']=pd.to_datetime(T[5][f.g.astype(int)],unit='s');f=feat(f,T);f.to_parquet(RUN+'mech_kalshi.parquet')
    k=f[f.t>='2024-07-01'].copy();t=tables(k,'kalshi');R=tab(k,'cat','class');s=k.series.value_counts();k['ser']=k.series.where(k.series.map(s)>=25,'other');t=pd.concat([t,pd.DataFrame(R+tab(k,'ser','series'))]);print(t.to_string(index=False));t.to_csv('out/mech_kalshi.csv',index=False)
    q=pd.read_parquet(RUN+'poly_yn_A.parquet');z=np.load(RUN+'poly_use.npz');yn=pd.read_parquet(eng.MY.replace('run/r3/bids/','data/r3/bids/')+'poly/markets2.parquet',columns=['yn']).yn.values;kk=(z['p']>0)&(z['p']<100)&(z['n']>0)&yn[z['g']];q=feat(q,[z[c][kk] for c in('g','ts','p','n','y')]);q['tk']=z['tk'][kk][q.ix.astype(int)];q.to_parquet(RUN+'mech_poly.parquet')
    t=tables(q,'poly');print(t.to_string(index=False));t.to_csv('out/mech_poly_A.csv',index=False)
