"""R2: $10,000 in real dollars, hourly, Jan 2020 to 26 Jun 2025: coins, perpetual, futures wallet, funding, top-ups, liquidation, gold fund with fee, late and partial fills."""
import sys, json; sys.path.insert(0,'/home/user/mint/research/fundamental/verify')
from rebuild import *
import numba as nb
K=dict(gross=True,rawcap=True,simple=True,adjust=False)
def mine(**kw):
    B,W=btc(**K,**kw); G=gold(**K,start='2014-09-29'); return B,W,G
@nb.njit
def run(S,F,H,fu,w,dv,gr,gw,gdv,rf,gsess,gday0,month0,fee_s,fee_p,slip,vs,late_part,topup,pair,use_real,flat,mm,gfee,mult,reset_btc_daily):
    """S spot, F perp, H perp high of the hour, fu funding rate at that hour, w wanted exposure of the Bitcoin half, dv daily vol; gr gold return booked at that hour, gw wanted gold weight, rf T-bill per hour"""
    n=len(S); cash=5000.; gold=0.; coins=0.; q=0.; M=0.; # coins; q = perp contracts (+long); M futures wallet; cash = gold half's cash
    E=np.zeros(n); cost=0.; fpaid=0.; ntop=0; toptot=0.; bigtop=0.; nliq=0; minm=9.; gcur=0.; wcur=-1.; out=np.zeros(10); liqloss=0.; bills=0.; fees=0.; liqh=-1; dead=False; lastE=5000.
    c=mult*(fee_s+slip); cp=mult*(fee_p+slip)
    x=5000.*pair/S[0]; coins=x; cost+=x*S[0]*c; M=5000.-x*S[0]*(1+c); q=-pair*5000./F[0]; cost+=pair*5000.*cp; M-=pair*5000.*cp; cur=0.
    pend=0.; tpend=-1
    for i in range(1,n):
        M+=q*(F[i]-F[i-1])
        if q<0 and not dead:
            m=(M+q*(H[i]-F[i]))/(-q*H[i]); 
            if m<minm: minm=m
            if m<=mm:   # liquidated at the hour's high, .5% penalty; coins stay, hedge reopened at once from coin sales
                nliq+=1; loss=-q*(H[i]-F[i])+(-q)*H[i]*(.005+cp); M-=loss; cost+=(-q)*H[i]*(.005+cp); liqloss+=-q*(H[i]-F[i]); q=0.
                if M<0: x=-M/S[i]; coins-=x; M=0.
                dead=not topup
        z=-q*F[i]*fu[i] if use_real else (-q*F[i]*flat/8760.)
        M+=z; fpaid+=z
        # gold half
        gold*=1+gr[i]; y=gold*gfee/8760.; gold-=y; fees+=y; y=cash*rf[i]; cash+=y; bills+=y
        Eb=coins*S[i]+M; Eg=gold+cash
        if month0[i]:   # 50/50 again, and the pair back to its size
            d=(Eb-Eg)/2; 
            cash+=d
            # sell/buy coins to fund d
            x=(Eb-d)*pair/S[i]-coins; k=mult*vs*dv[i]; M-=x*S[i]+abs(x)*S[i]*(c+k); cost+=abs(x)*S[i]*(c+k); coins+=x; M-=d
            Eb=coins*S[i]+M; t=(cur-coins*S[i]/Eb)*Eb/F[i]; y=abs(t-q)*F[i]*(cp+k); M-=y; cost+=y; q=t; dead=False
        if w[i]!=w[i-1] or (reset_btc_daily and gday0[i]):
            new=w[i]; 
            if late_part>0 and new!=cur: tpend=i+late_part; pend=new; new=cur+(new-cur)*.5
            cur=new; Eb=coins*S[i]+M; t=(cur*Eb-coins*S[i])/F[i]; k=mult*vs*dv[i]; y=abs(t-q)*F[i]*(cp+k); M-=y; cost+=y; q=t
        elif i==tpend:
            cur=pend; Eb=coins*S[i]+M; t=(cur*Eb-coins*S[i])/F[i]; k=mult*vs*dv[i]; y=abs(t-q)*F[i]*(cp+k); M-=y; cost+=y; q=t
        if topup and q<0 and M<-q*F[i]/6.:
            need=(-q*F[i]/3.-M)/(1+1/3.); x=need/S[i]; k=mult*vs*dv[i]; y=need*(c+cp+2*k); coins-=x; M+=need-y; q+=x*S[i]/F[i]; cost+=y; ntop+=1; toptot+=need; 
            if need/Eb>bigtop: bigtop=need/Eb
        if gsess[i] and gw[i]!=gcur:
            Eg=gold+cash; t=gw[i]*Eg; k=mult*vs*gdv[i]; y=abs(t-gold)*(mult*.0032+k); cash-=(t-gold)+y; gold=t; cost+=y; gcur=gw[i]
        E[i]=coins*S[i]+M+gold+cash
    E[0]=1e4
    return E,np.array([cost,fpaid,float(ntop),toptot,bigtop,float(nliq),minm,bills,fees,liqloss])
def inputs(late=0,A='2020-01-01',Z='2025-06-27'):
    B,W,G=mine(); idx=pd.date_range(A,Z,freq='h'); s=rd('bn'); f=rd('um'); one=pd.Timedelta('1h')
    S=s.c4.set_axis(s.index+one).reindex(idx).ffill(); Fp=f.c4.set_axis(f.index+one).reindex(idx).ffill().bfill(); Hh=np.maximum(f.c2.set_axis(f.index+one).reindex(idx).ffill().bfill(),Fp)
    fd=rd('fund'); fu=pd.Series(fd.c2.values,fd.index.round('h')).groupby(level=0).last().reindex(idx).fillna(0)
    w=W.reindex(idx).ffill().shift(late).bfill(); p=btc6(); p0=p[p.index.hour==0]; dv=ewvol(p0.pct_change(),20,1.).reindex(idx).ffill()
    q=rd('y_GCF').close.dropna(); r=q.pct_change(); st=lambda x:x.set_axis(x.index+pd.Timedelta('18h')); gr=st(r).reindex(idx).fillna(0); gw=st(G.w).reindex(idx).ffill().bfill(); gs=pd.Series(1,st(q).index).reindex(idx).fillna(0)
    rf=((tb().shift(1)-.0025)/8760).reindex(idx).ffill(); g2=st(ewvol(q.pct_change(),20,1.)).reindex(idx).ffill()
    return idx,[S.values,Fp.values,Hh.values,fu.values,w.values,dv.values,gr.values,gw.values,g2.values,rf.values,gs.values>0,(idx.hour==0),(idx.hour==0)&(idx.day==1)]
def go(late=0,part=0,topup=True,real=True,flat=.03,gfee=.004,mult=1.,daily=False,fee_s=.0005,fee_p=.0005,slip=.0003,A='2020-01-01'):
    idx,a=inputs(late,A); E,o=run(*a,fee_s,fee_p,slip,.02,part,topup,.75,real,flat,.01,gfee,mult,daily); E=pd.Series(E,idx); d=E[E.index.hour==0]; r=d.pct_change().dropna(); r.index=r.index-pd.Timedelta('1D'); s=stats(r,A,'2025-06-26')
    y=5.48*1e4; s|=dict(end=round(float(E.iloc[-1])),fall_hourly=round(float(100*(E/E.cummax()-1).min()),2),cost_usd=round(float(o[0])),funding_usd=round(float(o[1])),bills_usd=round(float(o[7])),fund_fee_usd=round(float(o[8])),topups=int(o[2]),largest_topup_pct_of_btc_half=round(100*float(o[4]),1),liquidations=int(o[5]),lowest_margin=round(float(o[6]),3)); return s,E
if __name__=='__main__':
    R={}; 
    for n,k in {'all costs, real funding, fund fee':{},'funding fixed at 3%':dict(real=False),'no funding at all':dict(real=False,flat=0.),'daily resets of the Bitcoin book, paid':dict(daily=True),'filled 1 h late':dict(late=1),'filled 6 h late':dict(late=6),'filled 24 h late':dict(late=24),'half now, rest 6 h later':dict(part=6),'spread x2':dict(slip=.0006),'spread x3':dict(slip=.0009),'costs x2':dict(mult=2.),'costs x3':dict(mult=3.),'PREREG cost scale (.10% Bitcoin)':dict(slip=.0005),'rough: 1 h late, spread x3, 3% funding':dict(late=1,slip=.0009,real=False),'no transfers at all':dict(topup=False)}.items():
        R[n],E=go(**k); print(f'{n:42s}',{x:R[n][x] for x in ['cagr','sharpe','sharpe_ex','fall','fall_hourly','end','cost_usd','funding_usd','topups','largest_topup_pct_of_btc_half','liquidations','lowest_margin']})
        for a_,b_ in (('all costs','ledger_actual_funding'),('funding fixed','ledger_3pct_funding')):
            if n.startswith(a_): d=E[E.index.hour==0].pct_change().dropna(); d.index=d.index-pd.Timedelta('1D'); d.to_frame('r').to_parquet(O+b_+'.parquet')
    # starting dates on the daily record since 2015
    B,W,G=mine(); r=acct(B,G)['2016-01-01':'2025-06-30']; r.to_frame('r').to_parquet(O+'matched.parquet')
    pd.DataFrame({'r':acct(B,G),'rb':B.r,'rg':G.r,'wb':B.w,'wg':G.w,'pb':B.price,'pg':G.price}).dropna().to_parquet(O+'parts.parquet')
    e=(1+r).cumprod(); L={}
    for y in (1,3,5):
        g=[]
        for s in pd.date_range('2016-01-01','2025-06-30',freq='MS'):
            z=s+pd.DateOffset(years=y)
            if z<=e.index[-1]: g.append(100*((e[z]/e[s])**(1/y)-1))
        L[f'{y}y']=dict(starts=len(g),worst=round(min(g),1),p25=round(np.percentile(g,25),1),median=round(np.median(g),1),best=round(max(g),1)); 
    L['by start year to end']={str(y):stats(r,f'{y}-01-01','2025-06-30') for y in range(2016,2025)}; print(L); R['starts']=L
    json.dump(R,open('/home/user/mint/research/fundamental/verify/r2_money.json','w'),indent=1,default=float)
