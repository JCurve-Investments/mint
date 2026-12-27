"""C. can losers be told from winners? at entry (episodes) and during the trade (held days). Version 6 (and 2 as argument)."""
import contextlib,io,sys as _s
from h1 import *
VN=_s.argv[1] if len(_s.argv)>1 else '6'
with contextlib.redirect_stdout(io.StringIO()): TB,E,F,W,D,CA,rec=main(VN)
E=E[E.part=='bitcoin'].reset_index(drop=True); b,k,ma,ev=VER[VN]; S,st,_=btc_layers(M,ma,ev); H=S[-1]; c0=st.v; rng=np.random.default_rng(5)
P1=p6[::4]; s_=pd.Series(P1); m200=s_.rolling(200).mean().values; gb=pd.read_csv('/tmp/e8/raw/b1/GBTC.csv',index_col=0,parse_dates=True); gb=cut(gb); dol=(gb.close*gb.volume).reindex(DAYS); vol=(dol.rolling(5,min_periods=3).mean()/dol.rolling(60,min_periods=20).mean()).shift(1).ffill(limit=5).values; c=M.g.reindex(pd.date_range(M.g.index[0],DAYS[-1])).ffill(); gg=(c.rolling(50).mean()/c.rolling(200).mean()-1).reindex(DAYS).shift(1).values
def lag(x,n): return np.r_[np.full(n,np.nan),x[:-n]]
CL=dict(swing=dv,swing_change=dv/lag(dv,20),strength_30d=(P1/lag(P1,30)-1)/(dv*30**.5),move_90d=(P1/lag(P1,90)-1)/(dv*90**.5),above_200d=P1/m200-1,volume=vol,gold_trend=gg,funding_7d=np.where(np.isnan(FN),np.nan,FN),since_30d_low=np.array([np.nan if i<30 else 30-np.argmin(P1[i-30:i+1]) for i in range(ND)],float))
ERA=[('2015-10-01','2018-01-01'),('2018-01-01','2020-01-01'),('2020-01-01','2022-01-01'),('2022-01-01','2024-01-01'),('2024-01-01','2025-07-01')]
def era(d): return np.clip(np.searchsorted([T(a) for a,_ in ERA],pd.to_datetime(d),side='right')-1,0,4)
def learn(X,y,e,w=None,wf=False,strict=True):
    """flag (True = halve) for each clue, learned outside its era. X: n x k with nan; y outcome per unit. returns flags n x k and the vote"""
    n,k=X.shape; Fl=np.zeros((n,k),bool); V=np.zeros(n)
    for a in range(5):
        tr=(e<a) if wf else (e!=a); te=e==a
        if tr.sum()<20 or not te.any(): continue
        sc=np.zeros(te.sum()); cnt=np.zeros(te.sum()); sctr=np.zeros(tr.sum()); ctr=np.zeros(tr.sum())
        for j in range(k):
            x=X[tr,j]; ok=x==x
            if ok.sum()<20: continue
            lo,hi=np.quantile(x[ok],[1/3,2/3]); yy=y[tr]; low=yy[ok&(x<=lo)].mean(); top=yy[ok&(x>=hi)].mean(); xt=X[te,j]
            Fl[te,j]=(xt>=hi) if top<low else (xt<=lo); sg=1 if top<low else -1; vt=np.where(xt>=hi,1,np.where(xt<=lo,-1,0))*sg; sc+=np.where(xt==xt,vt,0); cnt+=xt==xt; vr=np.where(x>=hi,1,np.where(x<=lo,-1,0))*sg; sctr+=np.where(ok,vr,0); ctr+=ok
        q=np.quantile(sctr/np.maximum(ctr,1),2/3); V[te]=sc/np.maximum(cnt,1)>q
    return np.c_[Fl,V.astype(bool)]
def score(Fl,P,wgt):
    """points a year: saved in losers, lost in winners, net, skill (net less a random halving of the same share of holding)"""
    s=-.5*(Fl*np.minimum(P,0)[:,None]).sum(0)/YR; l=.5*(Fl*np.maximum(P,0)[:,None]).sum(0)/YR; share=(Fl*wgt[:,None]).sum(0)/wgt.sum(); return s,l,s-l,s-l+.5*share*P.sum()/YR,share
def holm(p):
    o=np.argsort(p); q=np.empty(len(p)); m=0
    for r,i in enumerate(o): m=max(m,min(1,(len(p)-r)*p[i])); q[i]=m
    return q
def run(X,P,y,wgt,e,names,perm,nm,ND_=1000):
    # funding exists since 2020 only: its test uses its own rows through the nan rule
    out={}
    for wf in(False,True):
        s,l,net,sk,sh=score(learn(X,y,e,wf=wf),P,wgt); N=np.array([score(learn(perm(X),y,e,wf=wf),P,wgt)[3] for _ in range(ND_ if not wf else 300)]); pv=(1+(N>=sk).sum(0))/(1+len(N)); sd=N.std(0); out[wf]=pd.DataFrame(dict(saved_in_losers=s,lost_in_winners=l,net=net,skill=sk,share_halved=sh,null_mean=N.mean(0),spread=sd,p=pv),names)
    R=out[False]; R['holm']=holm(R.p.values); R['detectable']=2.49*R.spread; from statistics import NormalDist as Z_; R['detectable_holm']=(Z_().inv_cdf(1-.05/len(R))+.84)*R.spread; R=R.join(out[True][['net','skill','p']].add_prefix('wf_')); R.round(3).to_csv(HO+f'clues_{nm}_v{VN}.csv'); print(nm,len(P),'units, total points a year',P.sum()/YR); print(R.round(2).to_string()); return R
if __name__=='__main__':
    # entry: values known at the first purchase (6-hour books), daily series of the day before
    d0=np.array([DAYS.get_loc(T(x).normalize()) for x in E.entry]); X={c:v[d0] for c,v in CL.items()}; X['strength_30d']=E.state_strength.values; X['swing']=E.swing_pct.values; X['previous_result']=E.previous_points.values; ex=pd.to_datetime(E.exit.replace('open',None)); X['days_since_exit']=np.r_[np.nan,(pd.to_datetime(E.entry).values[1:]-ex.values[:-1])/np.timedelta64(1,'D')]; Xe=pd.DataFrame(X); P=E.points.values; wgt=(E.avg_size*E.days).values; e=era(E.entry); names=list(Xe)+['vote']
    # outcome used for learning: points (what the owner gets)
    def perm(X): return X[rng.permutation(len(X))]     # whole rows: keeps the clues' links with each other
    RE=run(Xe.values,P,P,wgt,e,names,perm,'entry')
    big=P>=5; print('winners of 5+ points',big.sum(),'their points',P[big].sum(),'share of flagged big winners, LOEO:',dict(zip(names,learn(Xe.values,P,e)[big].mean(0).round(2)))); print('rank link (Spearman) of clue with points:',Xe.corrwith(pd.Series(P),method='spearman').round(2).to_dict())
    pt=np.array([-.5*np.where(P<0,P,0).sum(),.5*P[P>0].sum()])/YR; print('ceiling: halving every loser saves',pt[0],'a year; halving every winner costs',pt[1])
    # during the trade
    on=H.max(0)>0; hd=H.mean(0)[::4]; pd_=.5*(H.mean(0)*r6).reshape(-1,4).sum(1); ep=np.full(ND,-1); X2={c:v.copy() for c,v in CL.items()}; age=np.full(ND,np.nan); op=age.copy(); ff=age.copy()
    for j,(a,z) in enumerate(zip(pd.to_datetime(E.entry),pd.to_datetime(E.exit.replace('open',str(DAYS[-1]))))):
        i0=(a-D0).days; i1=(z-D0).days; ii=np.arange(i0+1,min(i1+1,ND)); ep[ii]=j; age[ii]=ii-i0; op[ii]=(P1[ii]/p6[int((a-D0)/pd.Timedelta('6h'))]-1)/dv[ii]; ff[ii]=(np.maximum.accumulate(P1[ii])/P1[ii]-1)/dv[ii]
    X2.pop('since_30d_low'); X2|=dict(age=age,open_profit=op,fall_from_best=ff,gold_20d=np.r_[np.full(21,np.nan),(c.reindex(DAYS).values[20:-1]/c.reindex(DAYS).values[:-21]-1)][:ND]); keep=(ep>=0)&(hd>0)&(np.arange(ND)>=T0); X2=pd.DataFrame(X2)[keep]; P2=100*pd_[keep]; w2=hd[keep]; e2=era(DAYS[keep])
    def shift(X): return np.roll(X,rng.integers(30,len(X)-30),0)
    RD=run(X2.values,P2,P2,w2,e2,list(X2)+['vote'],shift,'during',1000 if VN=='6' else 300)
    # gold, description
    g=pd.read_csv(HO+f'trades_v{VN}.csv'); g=g[g.book=='gold']; print(g[['entry','exit','days','points','state_strength','swing_pct','dist_200d_pct','worst_point','given_back']].round(2).to_string())
    pd.concat([E[['episode','entry','exit','points']],Xe.round(4)],axis=1).to_csv(HO+f'clue_values_v{VN}.csv',index=False)
