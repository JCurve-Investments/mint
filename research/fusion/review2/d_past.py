"""Own account of X1 and E1 on real history, written from the rules; raw files only, except the project's daily crash income where said. Nothing after 30 June 2025."""
import numpy as np,pandas as pd
from numba import njit
END=pd.Timestamp('2025-07-01'); H=pd.Timedelta('1h')
def rd(f,**k): x=pd.read_csv(f,index_col=0,parse_dates=True,**k).sort_index(); return x[(x.index<END)&~x.index.duplicated(keep='last')]
bn=rd('/tmp/ext/binance_btcusdt_1h.csv').close; cb=rd('/tmp/ext/coinbase_btcusd_1h.csv').close; px=pd.concat([cb[cb.index<bn.index[0]],bn]); px.index+=H
D0=pd.Timestamp('2015-07-21'); DAY=pd.date_range(D0,'2025-06-29'); HR=pd.date_range(D0,END,freq='h'); P=px.reindex(HR).ffill().values; nd=len(DAY)
gl=rd('/tmp/e8/raw/y_GLD.csv').close.dropna(); gl.index=gl.index.normalize(); tb=pd.to_numeric(rd('/tmp/ext/dtb3.csv').iloc[:,0],errors='coerce').dropna(); IR=np.maximum(tb.reindex(pd.date_range('2009-01-02',END)).ffill().reindex(DAY).values/100-.0025,0)/365
fu=rd('/tmp/ext/binance_btcusdt_funding.csv').iloc[:,0]; fu=fu.groupby(fu.index.floor('D')).sum().reindex(DAY).values
kr=pd.read_csv('/home/user/mint/research/grand3/portfolio/out/daily.csv',index_col=0,parse_dates=True)['crash orders cautious']; KR=kr[kr.index<END].reindex(DAY).fillna(0).values
def vol(q): r=pd.Series(q).pct_change()**2; return np.sqrt(r.iloc[1:].ewm(alpha=1-.5**(1/20),adjust=False).mean()).reindex(range(len(q))).values
@njit
def book(q,v,avg,L,target,py,gentle):
    n=len(q); out=np.zeros(n); s=0.; val=1.; top=1.; pb=False; pl=False
    for i in range(n):
        if i: val*=1+s*(q[i]/q[i-1]-1); top=max(top,val)
        b=val<.85*top; l=q[i]<avg[i]; w=0.
        if i>=L and v[i]>0 and q[i]>q[i-L]:
            w=min(target/(v[i]*py**.5),1.)
            if gentle: w*=.5+.5*min((q[i]/q[i-L]-1)/(v[i]*L**.5),1.)
            if b: w*=.5
            if l: w*=.5
            w=min(w,.85)
        if w==0. or s==0. or abs(w-s)>.2 or b!=pb or l!=pl: s=w
        pb=b; pl=l; out[i]=s
    return out
def hourly(h,looks,gentle=True):
    """size by hour of the book that decides at hour h of the day"""
    q=P[h::24]; v=vol(q); a=pd.Series(q).rolling(200).mean().values; w=np.mean([book(q,v,a,L,.40,365.,gentle) for L in looks],0); o=np.zeros(len(P)); r=np.repeat(w,24); o[h:]=r[:len(P)-h]; return o
def gold():
    c=gl.reindex(pd.date_range(gl.index[0],END)).ffill(); up=(c.rolling(50).mean()>c.rolling(200).mean()).reindex(gl.index).values; v=vol(gl.values); k=gl.index.searchsorted(D0); g=gl.values; s=held=0.; val=top=1.; pb=False; o={}
    for i in range(k,len(g)):
        if i>k: val*=1+held*(g[i]/g[i-1]-1); top=max(top,val)
        b=val<.85*top; w=min(.12/(v[i]*252**.5),1.)*(.5 if b else 1.) if up[i] else 0.; w=min(w,.85); held=s
        if w==0 or s==0 or abs(w-s)>.2 or b!=pb: s=w
        pb=b; o[gl.index[i]]=held
    return pd.Series(o).reindex(DAY).ffill().fillna(0).values,c.reindex(DAY).values
WG,GP=gold(); GR=np.r_[0,GP[1:]/GP[:-1]-1]+.003/365          # GLD paid .40 a year, the plan pays .10
@njit
def acct(w,P,WG,GR,IR,F,KR,cr,cb,cg,drift):
    """w hourly size of the Bitcoin half. Coins are 37.5% of the account, futures bring it to target; result by UTC day"""
    n=len(IR); E=1.; X=G=0.; old=og=0.; R=np.zeros(n); low=np.zeros(n)
    for d in range(n):
        e0=E; lo=E; t=.5*WG[d-1 if d else 0]*E-G
        if d and (WG[d-1]!=og or abs(t)>drift*E): E-=abs(t)*cg; G+=t; og=WG[d-1]
        for j in range(24):
            i=24*d+j; t=.5*w[i]*E-X
            if w[i]!=old or (j==0 and abs(t)>drift*E): E-=abs(t)*cb; X+=t; old=w[i]
            m=X*(P[i+1]/P[i]-1); E+=m+((.375*e0-X)*F[d]+max(e0*(.625-cr)-G,0.)*IR[d]-.375*e0*.0025/365)/24; X+=m; lo=min(lo,E)
        E+=G*GR[d]; G*=1+GR[d]; E+=e0*KR[d]*(cr>0); R[d]=E/e0-1; low[d]=min(lo/e0-1,R[d])
    return R,low
F3=np.full(nd,.03/365)
def run(w,crash=True,actual=False,cb=.0012,cg=.0005): return acct(w,P,WG,GR,IR,np.where(np.isnan(fu),F3,fu) if actual else F3,KR,.1 if crash else 0.,cb,cg,.02)
cg=lambda r:100*np.expm1(np.log1p(r).mean(-1)*365)
def fall(r): e=np.cumprod(1+r); return 100*np.max(1-e/np.maximum(np.maximum.accumulate(e),1))
def infall(r,l): e=np.r_[1,np.cumprod(1+r)]; return max(fall(r),100*np.max(1-e[:-1]*(1+l)/np.maximum.accumulate(e)[:-1]))
def size(y,c,u): return c+u*(y-c)-max(u-1,0)*.015/365
def eq(x,y,c): u=(x-c).std()/(y-c).std(); return size(y,c,u)
def eqfall(y,c,f):
    a,b=.05,3.
    for _ in range(40): k=(a+b)/2; a,b=(k,b) if fall(size(y,c,k))<f else (a,k)
    return size(y,c,k)
def win(a): return (DAY>=a)&(DAY<='2025-06-26')
def blocks(n,B,L,seed): g=np.random.default_rng(seed); s=g.integers(0,n,(B,n//L+1)); return ((s[:,:,None]+np.arange(L)).reshape(B,-1)[:,:n])%n
L5=(20,25,30,35,40); SETS={'X1':(30,),'E1':L5,'20':(20,),'25':(25,),'35':(35,),'40':(40,),'10-30':(10,15,20,25,30),'30-50':(30,35,40,45,50),'15-60':(15,20,30,45,60),'28-32':(28,29,30,31,32)}
if __name__=='__main__':
    HB={(k,h):hourly(h,l) for k,l in SETS.items() for h in range(24)}; X0=[hourly(h,(30,),False) for h in range(24)]
    four=lambda k,s:np.mean([HB[k,(s+6*j)%24] for j in range(4)],0)
    Y=[('2015-10-01','2015'),('2020-01-01','2020')]
    print('A. usual hours 0,6,12,18')
    for t,kw in(('own, with crash income',{}),('own, raw files only',dict(crash=False)),('own, actual funding',dict(actual=True)),('own, double cost',dict(cb=.0024,cg=.001))):
        for k in('X1','E1'):
            r,l=run(four(k,0),**kw); print(f'{t:26s}{k}  '+'  '.join(f'{y}: {cg(r[win(a)]):.2f}/{fall(r[win(a)]):.2f} inside day {infall(r[win(a)],l[win(a)]):.2f}' for a,y in Y))
    A={k:[run(four(k,s)) for s in range(6)] for k in SETS}; S24={k:[run(HB[k,h]) for h in range(24)] for k in('X1','E1')}
    res=[]
    for a,y in Y:
        o=win(a); c=IR[o]; n=o.sum()
        print(f'\nB. since {y}: six shifts of four books (24 order hours)')
        for k in SETS:
            d=[cg(r[0][o])-cg(eq(r[0][o],x[0][o],c)) for r,x in zip(A[k],A['X1'])]; f=[cg(r[0][o])-cg(eqfall(x[0][o],c,fall(r[0][o]))) for r,x in zip(A[k],A['X1'])]; print(f'{k:6s} return {np.mean([cg(r[0][o]) for r in A[k]]):.2f} fall {np.mean([fall(r[0][o]) for r in A[k]]):.2f} v X1 same swing {np.mean(d):+.2f} [{min(d):+.2f} {max(d):+.2f}] same fall {np.mean(f):+.2f} [{min(f):+.2f} {max(f):+.2f}]')
        z=[fall(eq(r[0][o],x[0][o],c))-fall(r[0][o]) for r,x in zip(A['E1'],A['X1'])]; zi=[infall(eq(r[0][o],x[0][o],c),(lambda u:c+u*(x[1][o]-c))((r[0][o]-c).std()/(x[0][o]-c).std()))-infall(r[0][o],r[1][o]) for r,x in zip(A['E1'],A['X1'])]; print('worst fall of X1 of same swing less that of E1, six shifts:',np.round(z,2),'inside day',np.round(zi,2))
        d=[cg(r[0][o])-cg(eq(r[0][o],x[0][o],c)) for r,x in zip(S24['E1'],S24['X1'])]; zz=[fall(eq(r[0][o],x[0][o],c))-fall(r[0][o]) for r,x in zip(S24['E1'],S24['X1'])]; print(f'24 single books, one an hour: same swing mean {np.mean(d):+.2f} range {min(d):+.2f} {max(d):+.2f}, above 0 in {np.sum(np.array(d)>0)}/24; smaller fall in {np.sum(np.array(zz)>0)}/24, mean {np.mean(zz):+.2f}; fall range X1 {min(fall(r[0][o]) for r in S24["X1"]):.1f} {max(fall(r[0][o]) for r in S24["X1"]):.1f} E1 {min(fall(r[0][o]) for r in S24["E1"]):.1f} {max(fall(r[0][o]) for r in S24["E1"]):.1f}')
        for L in(20,91,180):
            ix=blocks(n,1500,L,L); v=np.mean([cg(r[0][o][ix])-cg(eq(r[0][o],x[0][o],c)[ix]) for r,x in zip(A['E1'],A['X1'])],0); v0=cg(A['E1'][0][0][o][ix])-cg(eq(A['E1'][0][0][o],A['X1'][0][0][o],c)[ix]); print(f'block {L}: error {v.std():.2f}, usual hours alone {v0.std():.2f}; share at or below 0 {np.mean(v<=0):.2f}')
        # years and trades, mean of the six shifts
        yr=DAY.year.values; Z=[(np.log1p(r[0])-np.log1p(size(x[0],IR,(r[0][o]-c).std()/(x[0][o]-c).std()))) for r,x in zip(A['E1'],A['X1'])]; dl=100*np.mean(Z,0)*o; N=n/365; print('by year (log points)',{int(q):round(dl[yr==q].sum(),2) for q in np.unique(yr[o])},'a year',round(dl.sum()/N,2))
        ly={int(q):np.mean([cg(r[0][o&(yr!=q)])-cg(eq(r[0][o&(yr!=q)],x[0][o&(yr!=q)],IR[o&(yr!=q)])) for r,x in zip(A['E1'],A['X1'])]) for q in np.unique(yr[o])}; print('leave one year out',{q:round(v,2) for q,v in ly.items()})
        h=four('X1',0)[::24][:nd]; on=((h>0)&o).astype(int); e=np.diff(np.r_[0,on,0]); sp=sorted([(i,j,dl[i:j].sum()) for i,j in zip(np.flatnonzero(e==1),np.flatnonzero(e==-1))],key=lambda q:-q[2]); print('best trades by difference',[(str(DAY[i])[:10],str(DAY[min(j,nd-1)])[:10],round(g,2)) for i,j,g in sp[:4]],'a year without best 1,2,3',[round((dl.sum()-sum(q[2] for q in sp[:k]))/N,2) for k in(1,2,3)])
        # by X1 own best two trades taken away
        yb=100*np.log1p(A['X1'][0][0])*o; s2=sorted(sp,key=lambda q:-yb[q[0]:q[1]].sum())[:2]; keep=o.copy(); 
        for i,j,_ in s2: keep[i:j]=False
        print("without the two trades that earned most",[(str(DAY[i])[:10],str(DAY[min(j,nd-1)])[:10]) for i,j,_ in s2],round(np.mean([cg(r[0][keep])-cg(eq(r[0][keep],x[0][keep],IR[keep])) for r,x in zip(A['E1'],A['X1'])]),2)); 
        for k in('X1','E1'): r=A[k][0][0]; print('  ',k,'itself without them',round(cg(r[keep]),2),'whole',round(cg(r[o]),2))
    S=[]
    for s0 in pd.date_range('2015-10-01','2024-06-01',freq='MS'):
        o=win(s0); c=IR[o]; q=[]
        for r,x in zip(A['E1'],A['X1']): w_=eq(r[0][o],x[0][o],c); q.append((cg(r[0][o])-cg(w_),fall(w_)-fall(r[0][o]),cg(r[0][o])-cg(x[0][o]),fall(x[0][o])-fall(r[0][o])))
        S.append((str(s0)[:7],*np.mean(q,0)))
    S=pd.DataFrame(S,columns='start swing smaller_fall raw rawfall'.split()); S.to_csv('starts_E1.csv',index=False,float_format='%.3f'); print('\nC. start months',len(S),'share above 0',(S.iloc[:,1:]>0).mean().round(2).to_dict()); print(S.describe().loc[['min','25%','50%','75%','max']].round(2).to_string()); T=S[S.start<='2022-12']; print('to Dec 2022:',(T.iloc[:,1:]>0).mean().round(2).to_dict()); print('starts that lose:',S.start[S.swing<0].tolist())
