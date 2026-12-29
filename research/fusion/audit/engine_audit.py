"""Parts 1, 3, 4 of the audit with the project's engine. Run from any folder: python3 -B engine_audit.py. Nothing after 26 June 2025 is counted."""
import sys,os; OUT=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0,'/home/user/mint/research/preserve')
from rules2 import *; from rules2 import _in3; import run
calendar(RD); run.DT=len(RD); END_=pd.Timestamp('2025-06-26'); X0=dict(mult=1.,late=0,bad=None,ev={},hurt=None); G=dict(F1=1.,HD=1.)
V={'refined MINT':('2',{}),'GROWTH':('4',{}),'CORE':('3',{}),'Full Trend':('6',{}),'Full Trend gentler':('6',G),'Best MINT':('1',{})}; TB=pd.to_numeric(pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce').dropna().reindex(pd.date_range('2009-01-02','2025-06-30')).ffill().reindex(RD).values/36500
def cp(M,**k): return NS(**(vars(M)|k))
def go(name,M,x=X0,sw={},gfee=0.,wbshift=0,wgshift=0):
    """returns daily returns, day's lowest point against its start, Bitcoin holding by day (share of account), gold holding by day"""
    ver,s=V[name]; a=(dict(ma=False,ev=False) if ver=='1' else VER[ver])|s|sw; c={}
    if ver=='1': I=run._in(M,x,dict(ma=False,ev=False),c)
    else: I=_in3(M,x,a,c)
    if gfee: I.pg=I.pg*np.exp(-gfee/365*np.arange(len(I.pg)))
    f=lambda w,n:w if n==0 else np.r_[np.zeros(n),w[:-n]] if n>0 else np.r_[w[-n:],np.repeat(w[-1],-n)]
    I.wb=f(I.wb,wbshift); I.wg=f(I.wg,wgshift)
    wB=.5*I.wb.reshape(-1,4).mean(1); wG=.5*np.r_[0,I.wg[:-1]]; bp=.5*I.wb*(M.p[6::6]/M.p[:-1:6]-1); bp=bp.reshape(-1,4).sum(1); gp=wG*np.r_[0,I.pg[1:]/I.pg[:-1]-1]
    if ver=='1': r,low=eng.record(M,I,x['mult']); return r.values,np.minimum(low,0),wB,wG,bp,gp
    if a.get('core'):
        r,W=one3(M,x,ver,s|sw,c); y,W,Gz=core3(M,I,x,a,x['mult'],np.full(len(M.kd),a.get('crash',.1)))
        d,ff,l=eng.ny(M); low=.6*(W*(l/np.r_[ff[0],ff[:-1]]-1)+Gz*M.glow*I.ses)+a.get('crash',.1)*M.km
        rb=np.r_[0,ff[1:]/ff[:-1]-1]; return y,np.minimum(np.minimum(low,y),0),.6*W,.6*Gz,.6*W*rb,.6*Gz*np.r_[0,I.pg[1:]/I.pg[:-1]-1]
    k=a.get('k',1.); cr=np.full(len(M.kd),a.get('crash',.1)); L=ledger(M,I,None,cr,1,k=k,coins=.375,crash=max(cr.max(),1e-9),mult=x['mult']); E=L[:,CI]
    return E[1:]/E[:-1]-1,np.minimum(L[1:,eng.COL.index('low')]-1,0),k*wB,k*wG,k*bp,k*gp
def on(s): return (RD>=pd.Timestamp(s))&(RD<=END_)
W1,W2=on('2020-01-01'),on('2015-10-01')
def intr(r,low): e=np.cumprod(1+r); e0=np.r_[1,e[:-1]]; pk=np.maximum.accumulate(e0); return max(100*np.max(1-e0*(1+low)/pk),fall(r))
if __name__=='__main__':
    M=REAL; MR=eng.world('real'); B={n:go(n,M) for n in V}
    c={}; chk=pd.DataFrame([dict(name=n,ret=cagr(one3(M,X0,*V[n],{})[0][W1]) if n!='Best MINT' else np.nan,mine=cagr(B[n][0][W1]),fall=fall(B[n][0][W1]),intraday=intr(B[n][0][W1],B[n][1][W1]),ret15=cagr(B[n][0][W2]),fall15=fall(B[n][0][W2]),intraday15=intr(B[n][0][W2],B[n][1][W2])) for n in V]); print(chk.round(2).to_string()); chk.to_csv(OUT+'reproduce.csv',index=False,float_format='%.3f')
    lateM=dict(X0,late=1); ir1=TB; pre=RD<pd.Timestamp('2020-01-01')
    T_=[('funding actual instead of 3%',dict(M=MR)),('funding zero',dict(M=cp(M,fund=M.fund*0))),('funding -3%',dict(M=cp(M,fund=-M.fund))),('costs x1.5',dict(x=dict(X0,mult=1.5))),('costs x2',dict(x=dict(X0,mult=2.))),('T-bills full rate (no 0.25 cut)',dict(M=cp(M,ir=ir1))),('T-bills 1 point lower, floor 0',dict(M=cp(M,ir=np.maximum(M.ir-.01/365,0)))),('T-bills zero',dict(M=cp(M,ir=M.ir*0))),('gold fund fee 0.40 instead of 0.10',dict(gfee=.003)),
        ('crash orders off, money in T-bills',dict(sw=dict(crash=0.))),('crash income half',dict(M=cp(M,kd=M.kd*.5))),('crash income zero, money still tied up',dict(M=cp(M,kd=M.kd*0))),('CORE reserve in T-bills',dict(sw=dict(res=0.))),('orders one step late (6 h, gold 1 session; CORE 6 h)',dict(x=lateM)),('Bitcoin one extra day late',dict(wbshift=4)),('CHEAT test: Bitcoin one step early',dict(wbshift=-1)),('CHEAT test: gold one session early',dict(wgshift=-1))]
    O=[]
    for t,k in T_:
        for n in V:
            if V[n][0]=='1' and 'crash' in t or n!='CORE' and 'reserve' in t or V[n][0]=='2' and 'crash' in t or n=='CORE' and ('CHEAT test: Bit' in t or 'extra' in t): continue
            k2=dict(k); m=k2.pop('M',M); r,l=go(n,m,**k2)[:2]
            for s,w in(('2020',W1),('2015-10',W2)): O.append(dict(assumption=t,version=n,start=s,ret=cagr(r[w]),fall=fall(r[w]),d_ret=cagr(r[w])-cagr(B[n][0][w]),d_fall=fall(r[w])-fall(B[n][0][w])))
    yr=RD.year.values
    for n in V:
        for s,w in(('2020',W1),('2015-10',W2)):
            b,l=B[n][0][w],B[n][1][w]; O.append(dict(assumption='worst fall inside the day',version=n,start=s,ret=cagr(b),fall=intr(b,l),d_ret=0.,d_fall=intr(b,l)-fall(b)))
            for tx in(.2,.3):                                                  # illustration: tax on each year's net gain, losses carried forward
                q=b.copy(); y=yr[w]; carry=0.; E=1.
                for z in np.unique(y): i=np.flatnonzero(y==z); g=E*(np.prod(1+q[i])-1); t=tx*max(g+carry,0); carry=min(carry+g,0.); e1=E+g; q[i[-1]]=(1+q[i[-1]])*(1-t/e1)-1; E=e1-t
                O.append(dict(assumption=f'tax {int(100*tx)}% of yearly net gain (illustration)',version=n,start=s,ret=cagr(q),fall=fall(q),d_ret=cagr(q)-cagr(b),d_fall=fall(q)-fall(b)))
    O=pd.DataFrame(O); O.to_csv(OUT+'assumptions.csv',index=False,float_format='%.3f')
    for s in('2020','2015-10'):
        q=O[O.start==s]; q=q.assign(c=q.d_ret.map('{:+.2f}'.format)+' / '+q.d_fall.map('{:+.2f}'.format)); print(s); print(q.pivot(index='assumption',columns='version',values='c').reindex(q.assumption.unique())[list(V)].to_string())
    # look-ahead proof: scramble every price after a moment; nothing decided before it may change
    rows=[]; rg=np.random.default_rng(1)
    for cut_ in('2017-12-10','2020-03-12','2021-05-19','2022-11-08','2024-08-05'):
        for hr in(0,6,12,18):
            h0=int((pd.Timestamp(cut_)-RD[0]).days*24+hr); p=M.p.copy(); p[h0+1:]*=np.exp(np.cumsum(rg.normal(0,.03,len(p)-h0-1))); u=M.g.copy(); z=u.index>pd.Timestamp(cut_); u[z]=u[z]*np.exp(np.cumsum(rg.normal(0,.03,z.sum()))); m=cp(M,p=p,g=u)
            for n in V:
                if n=='CORE': a0_=go(n,M); a1=go(n,m); dd=(pd.Timestamp(cut_)-RD[0]).days; ok=np.array_equal(a0_[2][:dd],a1[2][:dd]) and np.array_equal(a0_[3][:dd],a1[3][:dd]) and np.array_equal(a0_[0][:dd],a1[0][:dd]); bad=0 if ok else 1
                else:
                    ver,s=V[n]; a=(dict(ma=False,ev=False) if ver=='1' else VER[ver])|s; f=(lambda q:run._in(q,X0,a,{})) if ver=='1' else (lambda q:_in3(q,X0,a,{})); i0,i1=f(M),f(m); j=h0//6; dd=h0//24; bad=int((i0.wb[:j+1]!=i1.wb[:j+1]).sum()+(i0.wg[:dd+1]!=i1.wg[:dd+1]).sum()); after=int((i0.wb[j+1:]!=i1.wb[j+1:]).sum())
                rows.append(dict(cut=f'{cut_} {hr:02d}h',version=n,decisions_changed_before=bad,changed_after=after if n!='CORE' else np.nan))
    L=pd.DataFrame(rows); L.to_csv(OUT+'lookahead.csv',index=False); print('decisions changed before the scramble:',L.decisions_changed_before.sum(),'of',len(L),'tests; after:',L.changed_after.min())
    # benchmarks and part 4
    p=M.p[::24]; rb=p[1:]/p[:-1]-1; gg=M.g.reindex(pd.date_range(M.g.index[0],RD[-1])).ffill().reindex(RD).values; rg_=np.r_[0,gg[1:]/gg[:-1]-1]; pp=M.p; lb=(np.minimum.reduceat(M.L,np.arange(0,len(M.L),24))/p[:-1]-1)
    def half(cost=.001):
        o=np.zeros(len(rb)); a=b=.5
        for i in range(len(rb)):
            e0=a+b; a*=1+rb[i]; b*=1+rg_[i]; e=a+b
            if i+1<len(RD) and RD[i+1].month!=RD[i].month: e-=abs(a-e/2)*2*cost; a=b=e/2
            o[i]=e/e0-1
        return o
    r50=half(); R={n:(B[n][0],B[n][1]) for n in V}|{'Bitcoin':(rb,np.minimum(lb,0)),'gold (GLD)':(rg_,np.minimum(M.glow*RD.isin(M.g.index),rg_)),'50/50 monthly':(r50,np.minimum(.5*lb+.5*M.glow,r50)),'T-bills':(TB,TB*0)}
    pd.DataFrame({n:v[0] for n,v in R.items()},index=RD)[:'2025-06-26'].to_csv(OUT+'daily_engine.csv',float_format='%.8f'); Y=[];S=[]
    for n,(r,l) in R.items():
        for s,w in(('2020',W1),('2015-10',W2)):
            x=r[w]; ex=x-TB[w]; e=np.r_[1,np.cumprod(1+x)]; pk=np.maximum.accumulate(e); i=np.arange(len(e)); last=np.maximum.accumulate(np.where(e>=pk-1e-12,i,0)); yy=yr[w]; y={int(z):100*(np.prod(1+x[yy==z])-1) for z in np.unique(yy)}; full={z:v for z,v in y.items() if z!=2025 and not(z==2015)}; row=dict(name=n,start=s,ret=cagr(x),fall=fall(x),intraday=intr(x,l[w]),swing=100*x.std()*365**.5,sharpe=ex.mean()/ex.std()*365**.5,sortino=ex.mean()/np.sqrt((np.minimum(ex,0)**2).mean())*365**.5,under_days=int((i-last).max()),worst_year=min(full.values()),worst=min(full,key=full.get),worst_12m=100*(np.exp(np.lib.stride_tricks.sliding_window_view(np.log1p(x),365).sum(1)).min()-1))
            if n in V:
                g=[]; 
                for q,pn in((B[n][2],B[n][4]),(B[n][3],B[n][5])):
                    h=(q[w]>1e-9).astype(int); d=np.diff(np.r_[0,h,0]); g+=[pn[w][a:b].sum() for a,b in zip(np.flatnonzero(d==1),np.flatnonzero(d==-1))]
                g=np.sort(g)[::-1]; row|=dict(trades=len(g),top10_pts=100*g[:10].sum(),net_pts=100*x.sum(),top10_share=100*g[:10].sum()/x.sum(),winners=int((g>0).sum()),ret_without_top10=(x.sum()-g[:10].sum())/len(x)*36500)
            S.append(row)
            if s=='2015-10': Y.append(dict(name=n)|y)
    S=pd.DataFrame(S); Y=pd.DataFrame(Y); S.to_csv(OUT+'measures.csv',index=False,float_format='%.3f'); Y.to_csv(OUT+'years.csv',index=False,float_format='%.2f'); pd.set_option('display.width',250); print(S.round(2).to_string()); print(Y.round(1).to_string())
