"""Own real-lot dollar ledger with tax. 6-hour steps. Imports no team code (raw prices, raw funding, own weights)."""
from core_a import *
import sys
H,g,T=prices(),gold(),bills(); P=H[H.index.hour%6==0]; ix=P['2015-12-31 18:00':'2025-06-30 18:00'].index
WB=btc_weights(H).reindex(ix).ffill().fillna(0); WG,_=gold_weights(g); s=WG.copy(); s.index=s.index+pd.Timedelta(hours=24); GW=s.reindex(ix,method='ffill').values   # session close known at the next 00 UTC
q=g.copy(); q.index=q.index+pd.Timedelta(hours=24); GP=q.reindex(ix,method='ffill').values
f=cut(pd.read_parquet(V+'fund.parquet')); fd=pd.Series(f.c2.values,f.index).astype(float); fd=fd.groupby((fd.index.round('h')).ceil('6h')).sum().reindex(ix).fillna(0)
FU=np.where(ix<pd.Timestamp('2020-01-01'),.08/1460,fd.values); TB=T.shift(1).reindex(ix.normalize()).values; PX=P[ix].values; US=set(g.index)
class Lots:
    def __init__(s,meth='fifo'): s.L=[]; s.m=meth
    def units(s): return sum(l[0] for l in s.L)
    def trade(s,du,p,t):
        ev=[]
        while abs(du)>1e-14 and s.L and s.L[0][0]*du<0:
            j=0
            if s.m=='hifo': j=max(range(len(s.L)),key=lambda i:s.L[i][1]*np.sign(s.L[i][0]))   # sell the dearest coins first
            l=s.L[j]; y=np.sign(l[0])*min(abs(l[0]),abs(du)); ev.append((y*(p-l[1]),t-l[2])); l[0]-=y; du+=y
            if abs(l[0])<1e-14: s.L.pop(j)
        if abs(du)>1e-14: s.L.append([du,p,t])
        return ev
def run(a='2020-01-01',z='2025-06-27',pair=True,trend='perp',case=None,sep=False,k=1.,band=.10,meth='fifo',endtax=True,lowf=.3542,cf=.0085,idle=0.,gy=.004,W=WB,mult=1.,ratio=.375,flat=None,pc=.0009,gc=.0005):
    i0,i1=ix.searchsorted(pd.Timestamp(a)),ix.searchsorted(pd.Timestamp(z),'right'); e0=1e4; cash=e0; nm=('coin','perp','perp2','etf','gold'); L={n:Lots(meth) for n in nm}; U=dict.fromkeys(nm,0.); hedge=0.; tu=np.zeros(W.shape[1]); w=W.values; ev={n:[] for n in nm}; fee=dict.fromkeys(nm,0.); fin=intr=0.; carry=[]; bank=0.; E=[]; TX=np.zeros(i1-i0); taxp=0.; real=dict.fromkeys(nm,0.); wins=dict.fromkeys(nm,0.); pay=[]
    cst=dict(coin=cf,perp=pc,perp2=pc,etf=.0005,gold=gc); sh=.5/W.shape[1]*k; pend=False
    def val(p,z_): return cash+(U['coin']+U['etf'])*p+U['gold']*z_
    def tr(n,du,p,t):
        nonlocal cash
        if abs(du)*p<.01: return
        c=abs(du)*p*cst[n]*mult; cash-=c; fee[n]+=c
        if n in('coin','etf','gold'): cash-=du*p
        U[n]+=du; x=L[n].trade(du,p,t); ev[n]+=x
    def tax(t,last):
        nonlocal fin,intr,bank,ev,fee
        tot={n:sum(x[0] for x in ev[n]) for n in nm}
        for n in nm: real[n]+=tot[n]; wins[n]+=sum(max(x[0],0) for x in ev[n])
        if case=='net30':
            x=sum(tot.values())-sum(fee.values())+fin+intr-bank; bank=max(-x,0); o=.3*max(x,0)
        else:
            o=.312*sum(max(x[0],0) for n in('coin','perp','perp2') for x in ev[n])+.312*max(fin,0)+.312*max(intr,0)
            if case=='allwin': o+=.312*sum(max(x[0],0) for n in('etf','gold') for x in ev[n])
            else:
                S=sum(x[0] for x in ev['gold'] if x[1]<=1460)-fee['gold']+sum(x[0] for x in ev['etf'] if x[1]<=2920)-fee['etf']; G_=sum(x[0] for x in ev['gold'] if x[1]>1460)+sum(x[0] for x in ev['etf'] if x[1]>2920)
                if S<0<G_: m=min(-S,G_); S+=m; G_-=m
                for v in('S','G'):
                    y=S if v=='S' else G_
                    if y>0: m=min(y,bank); bank-=m; y-=m
                    elif v=='S': bank-=y; y=0
                    else: bank-=y; y=0
                    o+=(.312 if v=='S' else .13)*y
        ev={n:[] for n in nm}; fee=dict.fromkeys(nm,0.); fin=intr=0.; return o
    for t in range(i0,i1):
        p,gz=PX[t],GP[t]; new=t==i0
        if not new:
            dp=p-PX[t-1]; cash+=(U['perp']+U['perp2'])*dp; x=-(U['perp']+U['perp2'])*p*(FU[t]*lowf if flat is None else flat/1460); cash+=x; fin+=x
            for n,y in(('etf',.0025),('gold',gy)):
                x=U[n]*(p if n=='etf' else gz)*y/1460; cash-=x; fee[n]+=x
            e=val(p,gz); x=(max(.5*e-U['gold']*gz,0)+idle*max(.5*e-(U['coin']+U['etf'])*p-.25*abs(U['perp']+U['perp2'])*p,0))*max(TB[t]-.0025,0)/1460; cash+=x; intr+=x
        e=val(p,gz); last=t==i1-1
        if (case and ix[t].hour==0 and ix[t].day==1 and ix[t].month==(1 if case=='net30' else 4) and not new) or last:
            if last and case and endtax:
                for n in nm: tr_=L[n].trade(-L[n].units(),gz if n=='gold' else p,t); ev[n]+=tr_
            if case: x=tax(t,last); cash-=x; taxp+=x; TX[t-i0]=x; pay.append((str(ix[t])[:10],round(x)))
            e=val(p,gz)
            if last: E.append(e); break
        res=new or (ix[t].hour==0 and ix[t].day==1)
        for j in range(W.shape[1]):
            if res or w[t,j]!=w[t-1,j]: tu[j]=w[t,j]*sh*e/p; pend=True
        dq=0.
        if pair and (new or (ix[t].hour==0 and abs(hedge*p/(ratio*e)-1)>band)): dq=ratio*e/p-hedge; hedge+=dq; tr('coin',dq,p,t)
        if trend=='perp':
            if sep:
                if dq: tr('perp2',-dq,p,t)
                if pend: tr('perp',tu.sum()-U['perp'],p,t)
            elif pend or dq: 
                want=(tu.sum() if pend else U['perp']+hedge-dq)-hedge; tr('perp',want-U['perp'],p,t)
            pend=False
        else:
            if dq: tr('perp2',-dq,p,t)
            if pend and (trend=='coin' or (ix[t].hour==18 and ix[t].normalize() in US) or new):
                n='etf' if trend=='etf' else 'coin'; tr(n,tu.sum()-U[n]+(hedge if n=='coin' else 0),p,t); pend=False
        if res or GW[t]!=GW[t-1]: tr('gold',GW[t]*.5*k*e/gz-U['gold'],gz,t)
        E.append(val(p,gz))
    E=pd.Series(E,ix[i0:i1]); d=E[E.index.hour==0]; tx=pd.Series(TX,E.index).cumsum()[d.index].diff().fillna(0); r=((d+tx)/d.shift(1)-1).dropna(); y=(ix[i1-1]-ix[i0]).days/365
    return dict(cagr=100*((E.iloc[-1]/e0)**(1/y)-1),end=E.iloc[-1],vol=100*r.std()*365**.5,tax=taxp,real={a:round(b) for a,b in real.items()},wins={a:round(b) for a,b in wins.items()},E=E,sharpe=r.mean()/r.std()*365**.5,fall=100*(d/d.cummax()-1).min(),pay=pay)
def eq(vol,**kw):
    k=1.
    for _ in range(3): k*=vol/run(**kw,k=k)['vol']
    return k
S={'base':{},'pair dropped, T-bills':dict(pair=False,idle=1.),'spot fund, cheap gold fund':dict(pair=False,idle=1.,trend='etf',gy=.001)}
if __name__=='__main__':
    O={}; b0=run(); print('base pre-tax',{a:b for a,b in b0.items() if a not in('E','pay')})
    for win,d in (('2020',{}),('2016',dict(a='2016-01-01',z='2025-06-30'))):
        v=run(**d)['vol']; O[win]={}
        for n,s_ in S.items():
            k=eq(v,**d,**s_); o=dict(k=round(k,3),before=round(run(k=k,**d,**s_)['cagr'],2))
            for c in('vda','net30','allwin'):
                x=run(case=c,k=k,**d,**s_); y=run(case=c,k=k,endtax=False,**d,**s_); o[c]=dict(cagr=round(x['cagr'],2),no_end_sale=round(y['cagr'],2),tax=round(x['tax']),end=round(x['end']),realised=x['real'],wins=x['wins'])
            O[win][n]=o; print(win,n,json.dumps(o,default=float))
    put('tax_waterfall',O)
