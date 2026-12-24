from core import *
H=pd.Timedelta('1h')
def ledger(px,mode,B,G,start='2020-01-01',end='2025-06-27',real=None,fund=.03,up=.01,hold=0.,bfee=.0005,bslip=.0003,imp=.02,gfee=.0025,gslip=.0007,cap0=10000.,pairs=True,record=True):
    """mode daily|monthly|rule. Books 0-3 bitcoin, 4 gold. Every cash flow is rounded to the cent."""
    R=lambda x:round(x+0.,2)
    ts=pd.date_range(start,end,freq='h'); P=px.reindex(ts).values; first=ts[0]+DAY
    bi=[dict(zip(b.index,zip(b.w.values,b.dw.values,b.sd.values))) for b in B]; gd={d:(r.price,r.pos,r.dw,r.sd,r.rf) for d,r in G.iterrows()}
    cash=cap0; u=[0.]*5; basis=[0.]*5; ent=[False]*5; T=dict(fee_buy=[0,0],fee_sell=[0,0],slip=[0,0],real=[0,0],funding=0.,upkeep=0.,interest=0.,gold_hold=0.,turn=[0,0],n_rule=[0,0],n_reb=[0,0],cost_rule=0.,cost_reb=0.)
    O=[];Eh=np.zeros(len(ts)); mincash=9e9; gp=G.price.ffill().loc[ts[0]-DAY]; rf=0.; daily=[]; lastm=ts[0].month
    def val(k,p): return u[k]*p
    def eq(p): return cash+(u[0]+u[1]+u[2]+u[3])*p+u[4]*gp
    def trade(k,t,tu,p,sd,why):
        nonlocal cash,mincash
        d=tu-u[k]; a=k==4; no=R(abs(d)*p)
        if no<.01 and tu!=0: return
        fee=R(no*(gfee if a else bfee)); sl=R(no*((gslip if a else bslip)+imp*sd))
        if d>0: cash=R(cash-no-fee-sl); basis[k]+=no; T['fee_buy'][a]+=fee
        else:
            fr=min(1,-d/u[k]); cb=basis[k]*fr; basis[k]-=cb; T['real'][a]+=no-cb; cash=R(cash+no-fee-sl); T['fee_sell'][a]+=fee
        u[k]=tu; T['slip'][a]+=sl; T['turn'][a]+=no; T['n_rule' if why!='rebalance' else 'n_reb'][a]+=1; T['cost_rule' if why!='rebalance' else 'cost_reb']+=fee+sl; mincash=min(mincash,cash)
        if record:O.append((t,'gold' if a else f'btc_book{k*6:02d}','BUY' if d>0 else 'SELL',abs(d),p,no,fee,sl,cash,why))
    for i,t in enumerate(ts):
        p=P[i]; h=t.hour
        if h%6==0 and i:
            E=eq(p); bv=sum(u[:4])*P[i-6]
            if t>first and pairs:   # accrue for the 6 hours just ended
                r=fund/1460 if real is None else real.get(t.normalize() if h else t-DAY,fund/365)/4
                f=R((.75*E/2-bv)*r); c=R(up/1460*E/2); cash=R(cash+f-c); T['funding']+=f; T['upkeep']+=c
            if h==0:
                x=R(max(E/2-u[4]*gp,0)*rf/365); g=R(u[4]*gp*hold/365); cash=R(cash+x-g); T['interest']+=x; T['gold_hold']+=g
                daily.append((t-DAY,eq(p),sum(u[:4])*p,u[4]*gp,cash))
            if t>=first and t<ts[-1]:
                k=h//6; w,dw,sd=bi[k][t]; E=eq(p)
                why='enter' if not ent[k] and w>0 else 'rule' if dw!=0 else 'rebalance'
                if why!='rebalance' or mode=='daily' or (mode=='monthly' and t.day==1):
                    if w>0 or u[k]>0: trade(k,t,w*E/8/p,p,sd,why)
                ent[k]=True
        if h==21 and t.normalize() in gd:
            pr,w,dw,sd,rf2=gd[t.normalize()]; rf=rf2
            if pr==pr:
                gp=pr
                if t>=first:
                    E=eq(p); why='enter' if not ent[4] and w>0 else 'rule' if dw!=0 else 'rebalance'
                    if why!='rebalance' or mode=='daily' or (mode=='monthly' and t.month!=lastm):
                        if w>0 or u[4]>0: trade(4,t,w*E/2/pr,pr,sd,why)
                    ent[4]=True
                lastm=t.month
        Eh[i]=eq(p)
    p=P[-1]; un=[sum(u[:4])*p-sum(basis[:4]),u[4]*gp-basis[4]]; pv=sum(u[:4])*p+u[4]*gp
    lhs=cap0+sum(T['real'])+sum(un)-sum(T['fee_buy'])-sum(T['fee_sell'])-sum(T['slip'])+T['funding']-T['upkeep']+T['interest']-T['gold_hold']
    D_=pd.DataFrame(daily,columns=['date','equity','btc_val','gold_val','cash']).set_index('date'); e=pd.concat([pd.Series([cap0]),D_.equity]).values
    s=stat(pd.Series(e[1:]/e[:-1]-1)); yrs=len(D_)/365; av=D_.equity.mean()
    dd=lambda x:round(100*(1-x/np.maximum.accumulate(x)).max(),2)
    T.update(unreal=un,start=cap0,end_cash=cash,pos_value=pv,end_equity=cash+pv,recon_gap=round(lhs-cash-pv,6),dd_daily=dd(e),dd_6h=dd(Eh[::6]),dd_1h=dd(Eh),min_cash=mincash,avg_equity=av,turnover_per_yr_x=[x/av/yrs for x in T['turn']],trades_per_yr=(sum(T['n_rule'])+sum(T['n_reb']))/yrs,**{k:s[k] for k in('cagr','arith','sharpe','days')})
    return T,pd.DataFrame(O,columns='time asset side units price notional fee slippage cash_after reason'.split()),D_
