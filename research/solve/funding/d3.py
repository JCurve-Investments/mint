"""Design 3"""
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): 
    from t6 import *
    import t1
p,ix,w=t1.p,t1.ix,t1.w
def sim3(n=.04,m=.2,A=10000,cost=1.,fee=.5,up=1.5,lo=.5,wal=.01):
    q=M=0.;W=wal;x=np.zeros(len(i));L=np.zeros((len(i),3));mv=0;liq=0;dry=0;use=np.zeros(len(i));ff=cost*fee/A
    for t in range(1,len(i)):
        g=0.
        if q>0:
            if M-q*(hh[t]-c[t-1])<.01*q*hh[t]: liq+=1
            M-=q*(c[t]-c[t-1]); pay=q*c[t]*F[t]; M+=pay; g+=pay-(q*c[t]*(rh[t]+.0025)+(m*q*c[t]+wal)*rh[t])/8760; tg=m*q*c[t]
            if M>up*tg: W+=M-tg; M=tg; mv+=1; g-=ff
            elif M<lo*tg:
                d=min(max(W,0),tg-M)
                if d>0: M+=d; W-=d; mv+=1; g-=ff
                else: dry+=1
        if S16[t]:
            if on[t] and q==0: q=n/c[t]; M=m*n; W=wal; g-=cost*n*1.2e-3+2*ff; mv+=2
            elif not on[t] and q>0: g-=cost*q*c[t]*1.2e-3+2*ff; mv+=2; q=0.;M=0.
            elif q>0:
                if q*c[t]>1.15*n or q*c[t]<.85*n: g-=cost*abs(n-q*c[t])*1.2e-3; q=n/c[t]
                if W<.5*wal or W>2*wal: W=wal; g-=ff; mv+=1
        x[t]=g; use[t]=(q>0)*(n*(1+m)+wal)
        if q>0: L[t]=[max(M,0),max(M,0)-q*c[t]*f1[t],max(M,0)-q*c[t]*f24[t]]
    return pd.Series(x,i),L,pd.Series(use,i),dict(moves_a_year=round(mv/5.41,1),liquidated=liq,hours_wallet_empty=dry)
if __name__=='__main__':
    b=pd.read_csv('/home/user/mint/research/bottle2/base_btc.csv',index_col=0,parse_dates=True).held; gg=pd.read_csv('/home/user/mint/research/bottle2/base_gold.csv',index_col=0,parse_dates=True).held; hb=b.reindex(ix).ffill(); hg=gg.reindex(pd.date_range(gg.index[0],END)).ffill().reindex(ix)
    R1=t1.pair(ix,w,t1.C,t1.B,p.tb,1); R1x=t1.pair(ix,w,t1.C,t1.B,p.tb,1,k=2.); days=pd.date_range('2020-02-01','2025-06-30'); out={}
    for n in(.04,.03,.05):
        for A in(10000,50000):
            for cst in(1.,2.):
                if cst==2 and n!=.04: continue
                x,L,u,o=sim3(n,A=A,cost=cst); d=4*x.groupby(x.index.floor('D')).sum(); op=L[:,0]>0; fl=4*.019*pd.Series(L[:,1],i).groupby(i.floor('D')).mean()/365
                if cst==1: print(f'-- short {n:.0%} x4, ${A}',o,'perp part before failures since 2022',stat(d,'2022'),'all',stat(d),'failures cost since 2022 %.2f'%(100*fl['2022':].sum()/3.5),'loss of one exchange: 1h worst %.2f, 99pct %.2f; bare 24h worst %.2f, 99pct %.2f'%(100*L[:,1].max(),100*np.quantile(L[op,1],.99),100*L[:,2].max(),100*np.quantile(L[op,2],.99)))
                um=4*u.groupby(u.index.floor('D')).max()
                for m in(1.,.6,.38):
                    idle=(1-m*.5*(hb+hg)-.05); use=um.reindex(ix).fillna(0); short=(use-idle).clip(lower=0); rest=(idle-use).clip(lower=0).shift(1).fillna(0); band=rest.copy()
                    last=0.
                    for k_ in range(len(band)):   # pair size follows idle money only when 5 points off, or too big
                        v=rest.iloc[k_]; 
                        if v<last or v>last+.05: last=v
                        band.iloc[k_]=last
                    RR=R1 if cst==1 else R1x; ch=cst*5e-4*band.diff().abs().fillna(0)*w.shift(1).fillna(0); pr=(RR.main*band-ch).reindex(days).fillna(0); tot=d+pr-fl
                    fit=(short['2022':]>0).mean(); print(f'   MINT {m:.0%} cost x{cst:.0f}: account since 2022',stat(tot,'2022'),'2023',stat(tot,'2023'),'all 2020',stat(tot),'pair part',stat(pr,'2022')[:2],'days the perp money is not idle %.2f'%fit,years(tot) if cst==1 else ''); out[(n,A,cst,m)]=tot
    pd.DataFrame({'_'.join(map(str,k)):v for k,v in out.items() if k[0]==.04}).round(9).to_csv('daily_d3.csv')
    # model of the .01 contract
    yb=p.b*365/p.dte.where(p.dte>=5); yb=yb.ffill(); 
    for M_ in(4000,20000):
        e=pd.Series(0.,ix); e+=w.shift(1).fillna(0)*(.6*(yb.shift(1)-p.rf.shift(1))-.6*.0025-.6*.36*p.rf.shift(1)).fillna(0)*p.days/365; chg=w.diff().abs().fillna(0); e-=chg*(.6*5e-4+.6*5e-4+1/1070*.6); e-=w*.6*p.S.pct_change().abs().fillna(0)*2*(5e-4+1e-3/2)*.5
        print('model of .01 contract on the sleeve: 2022',stat(e,'2022'),'2023',stat(e,'2023'),'40% of account',round(.4*stat(e,'2022')[0],2)); break
