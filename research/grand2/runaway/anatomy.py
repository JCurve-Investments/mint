"""Runaway orders: how often, how large, how fast back, how much is news. A sweep that ends 10+ cents from the median of the five sweeps before it."""
from eng import *
pd.set_option('display.width',250,'display.max_rows',500,'display.max_columns',40)
@nb.njit
def look(ts,py,n,side,st,sa,sb,sst,close):
    out=[]; med=np.empty(5)
    for i in range(len(st)-1):
        for k in range(sst[i]+3,sst[i+1]):
            m=min(5,k-sst[i])
            for q in range(m): med[q]=py[sb[k-1-q]]
            f=np.median(med[:m]); a,b=sa[k],sb[k]; s=side[a]; j=py[b]-f if s else f-py[b]     # jump in the taker's direction
            if j<10: continue
            sz=0.
            for x in range(a,b+1): sz+=n[x]
            r=[np.nan]*3
            for w,h in enumerate((60_000_000,300_000_000,3600_000_000)):
                T=ts[b]+h; y=b+1
                # last price known at T (the jump itself if nothing traded)
                while y<st[i+1] and ts[y]<=T: y+=1
                r[w]=py[y-1] if y-1>b else np.nan
            y=b+1
            while y<st[i+1] and ts[y]<ts[b]+60_000_000: y+=1
            nx=py[y] if y<st[i+1] else np.nan
            out.append((i,ts[a],f,py[b],(1. if s else 0.),sz,b-a+1.,r[0],r[1],r[2],nx,float(ts[a]-ts[sb[k-1]])/6e7,py[sb[k-1]],float(ts[a]-ts[st[i]])/3.6e9,float(close[i]-ts[b])/3.6e9,k-sst[i]))
    return out
R=[];tot=[]
for w in('design','late'):
    X=Data(w);A=X.A; o=pd.DataFrame(np.array(look(A['ts'],A['py'],A['n'],A['side'],A['st'],X.sa,X.sb,X.sst,A['close'])),columns='i t f jump s size prints p1 p5 p60 nx quiet last age hrs k'.split())
    i=o.i.astype(int); 
    for c in('cat','event','ticker'): o[c]=X.C[c].values[i]
    o['yes']=X.C.yes.values[i]; R.append(o)
    c=pd.DataFrame(dict(cat=X.C['cat'].values[X.sc],m=pd.to_datetime(A['ts'][X.sa],unit='us').to_period('Q').astype(str))); tot.append(c.value_counts().rename('n').reset_index())
o=pd.concat(R); o['J']=np.where(o.s==1,o.jump-o.f,o.f-o.jump); sg=np.where(o.s==1,1,-1)
for c in('p1','p5','p60','nx'): o['b_'+c]=np.where(o[c].isna(),np.nan,((o.jump-o[c])*sg/o.J>=.5)*100.)
o['news']=(100*o.yes-o.f)*sg/o.J*100          # share of the jump that the final outcome supports, mean over many
o['val']=(o.jump-100*o.yes)*sg                # cents earned by the one who sold at the end of the jump, held to the end
o['fromlast']=(o.jump-o['last'])*sg; o['burst']=o.fromlast/o.J    # part of the jump made by this order itself
o['q']=pd.to_datetime(o.t,unit='us').dt.to_period('Q').astype(str); o['day']=o.t//(24*3.6e9)
o.to_parquet(S+'anat.parquet'); T=pd.concat(tot)
def tb(v,by):
    g=v.groupby(by,observed=True); r=g.agg(n=('J','size'),events=('event','nunique'),jump=('J','median'),size=('size','median'),b1=('b_p1','mean'),b5=('b_p5','mean'),b60=('b_p60','mean'),nxt=('b_nx','mean'),traded5=('p5',lambda x:100*x.notna().mean())); r['support']=100*g.apply(lambda z:((100*z.yes-z.f)*np.where(z.s==1,1,-1)).sum()/z.J.sum()); m=g.apply(lambda z:pd.Series(cl(z.val,np.ones(len(z)),z.event)[:2])); r['earn'],r['se']=m[0],m[1]; return r.round(1)
o['kind']=np.where(o.fromlast>=.7*o.J,'one order made it','price had already moved')
o['per']=np.where(o.q<'2024Q3','A',np.where(o.q<'2025Q1','B','C')); out={}
print('share of sweeps',len(o)/T.n.sum()); print(tb(o,['per','kind'])); a=o[(o.kind=='one order made it')]
r=a.groupby('q').size()/T.groupby('m').n.sum(); print((1000*r).round(1).rename('runaways per 1000 orders').to_string())
rc=1000*a.groupby('cat').size()/T.groupby('cat').n.sum(); print(rc.round(1).to_string())
a=a.copy();a['buy']=a.s;a['jb']=pd.cut(a.J,[9.9,15,20,30,50,100]);a['hb']=pd.cut(a.hrs,[0,1,3,12,24,72,1e6]);a['hour']=pd.to_datetime(a.t,unit='us').dt.hour//4*4;a['ab']=pd.cut(a.age,[-1,1,6,24,96,1e6]);a['kb']=pd.cut(a.k,[0,10,30,100,1000,1e7]);a['sb']=pd.cut(a['size'],[0,5,20,100,1000,1e8]);a['pb']=pd.cut(a.prints,[0,1,3,10,1e5])
for c in('q','cat','jb','hb','hour','ab','kb','sb','pb','buy'): x=tb(a,c); out[c]=x; print('\n##',c); print(x[x.n>30].to_string())
pd.concat(out).to_csv(H+'/out/anatomy.csv')
