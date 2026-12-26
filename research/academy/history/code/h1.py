"""trade book, episodes, falls, missed rises, winners: versions 6 and 2"""
from lib import *
M=world(); I=allin(M); VER={'6':('e',{},True,True),'2':('m',dict(crash=0),False,False)}
p=M.p[::6]; p6=p[:-1]; r6=p[1:]/p6-1; n6=len(p6); T6=4*T0; day=np.arange(n6)//4; hrs=pd.date_range(D0,periods=n6+1,freq='6h'); swing=pd.Series(r6).pow(2).ewm(alpha=1/80).mean().pow(.5).values   # only for labels inside a day
dv=evol(np.r_[p6[::4]]); dv=np.nan_to_num(dv,nan=.04); dr=p[4::4]/p[:-1:4]-1; shock=np.abs(dr)>2.5*dv     # day's move against the swing known at its start
def main(n):
    b,k,ma,ev=VER[n]; X=ledger(M,I[b],**k); S,st,_=btc_layers(M,ma,ev); G,GB,gap,vg=gold_layers(M,ev); H=S[-1]; rg=np.r_[0,I[b].pg[1:]/I[b].pg[:-1]-1]; vb=I[b].vb; c0=st.v; rows=[]
    dH=np.abs(np.diff(H,axis=1,prepend=0)); cost=.125*dH*(P0['cf']+P0['slip']+P0['sv']*c0); pnl=.125*H*r6; on=H.max(0)>0; EP=[(a,z) for a,z in spells(on) if z>T6]; epi=np.full(n6+1,-1); 
    for j,(a,z) in enumerate(EP): epi[a:z]=j+1
    def row(book,a,z,h,P,C,pr,v,**extra):
        cum=np.cumsum(P); best=max(cum.max(),0); up=pr[a:z+1]/pr[a]-1; w=h[a:z]; return dict(version=n,book=book,**extra,avg_size=w.mean(),size_at_entry=w[0],max_size=w.max(),entry_price=pr[a],exit_price=pr[z],price_move_pct=100*(pr[z]/pr[a]-1),points=100*(P.sum()-C),costs=100*C,worst_point=100*min(cum.min(),0),best_point=100*best,given_back=100*(best-cum[-1]),best_price_move_pct=100*up.max(),worst_price_move_pct=100*up.min())
    for h in range(4):
        q=p[h::4]; v=np.nan_to_num(evol(q),nan=.04); m=pd.Series(q).rolling(200).mean().values; last=None
        for a,z in spells(H[h]>0):
            i=(a-h)//4; C=cost[h,a:z].sum()+(cost[h,z] if z<n6 else 0); sigon=i-next((x for x in range(i,-1,-1) if not st.on[h,h+4*x]),i)-1; x=row('btc %02d'%(6*h),a,z,H[h],pnl[h,a:z],C,p,None,entry=str(hrs[a]),exit=str(hrs[z]) if z<n6 else 'open',days=(z-a)/4,episode='B%03d'%epi[a] if epi[a]>0 else '')
            x.update(state_strength=(q[i]/q[i-30]-1)/(v[i]*30**.5) if i>=30 else np.nan,trend_age_days=sigon,days_since_30d_low=i-(i-30+int(np.argmin(q[i-30:i+1]))) if i>=30 else np.nan,swing_pct=100*v[i],dist_200d_pct=100*(q[i]/m[i]-1) if m[i]==m[i] else np.nan,below_200d=bool(st.lo[h,a]),brake=bool(st.br[h,a]),previous_points=last[0] if last else np.nan,days_since_exit=(a-last[1])/4 if last else np.nan)
            last=(x['points'],z)
            if z>T6: rows.append(x)
    gp=np.r_[I[b].pg[0],I[b].pg]; gH=G[-1]; gd=np.abs(np.diff(gH,append=gH[-1])); last=None
    for j,(a,z) in enumerate(spells(gH>0)):
        ix=np.arange(a,z); C=.5*gd[max(a-1,0):z].sum()*P0['gc']; x=row('gold',a,z,gH,.5*gH[a:z]*rg[a:z],C,gp,None,entry=str(DAYS[a].date()),exit=str(DAYS[z].date()) if z<ND else 'open',days=z-a,episode='G%02d'%j); i=a-1
        x.update(state_strength=(M.g.asof(DAYS[i])/M.g.asof(DAYS[max(i-90,0)])-1)*100,trend_age_days=np.nan,swing_pct=100*vg[i],dist_200d_pct=100*gap[i],below_200d=False,brake=bool(GB[a]),previous_points=last[0] if last else np.nan,days_since_exit=a-last[1] if last else np.nan); last=(x['points'],z)
        if z>T0: rows.append(x)
    TB=pd.DataFrame(rows); TB.round(3).to_csv(HO+f'trades_v{n}.csv',index=False)
    # episodes
    E=[]; sig6=swing
    for (a,z),(j) in zip(EP,range(1,len(EP)+1)):
        t=TB[TB.episode=='B%03d'%j]; P=pnl[:,a:z].sum(0)-cost[:,a:z].sum(0); P[-1]-=cost[:,z].sum() if z<n6 else 0; cum=np.cumsum(P); d=a//4; b0=max(cum.max(),0); wt=t.points.values
        E.append(dict(version=n,episode='B%03d'%j,entry=str(hrs[a]),exit=str(hrs[z]) if z<n6 else 'open',days=(z-a)/4,trades=len(t),avg_size=H[:,a:z].mean(),max_size=H.mean(0)[a:z].max(),price_move_pct=100*(p[z]/p[a]-1),points=100*P.sum(),costs=100*cost[:,a:z+1].sum(),worst_point=100*min(cum.min(),0),best_point=100*b0,given_back=100*(b0-cum[-1]),shock_points=100*(P*shock[day[a:z]]).sum(),reached_profit=bool(p[a:z+1].max()/p[a]-1>=dv[min(d,ND-1)]*10**.5),**{c:t[c].iloc[0] for c in ['state_strength','days_since_30d_low','swing_pct','dist_200d_pct','below_200d','brake']}))
    E=pd.DataFrame(E); E['previous_points']=E.points.shift(); E.insert(0,'part','bitcoin'); g=TB[TB.book=='gold'].copy(); g.insert(0,'part','gold'); E=pd.concat([E,g[[c for c in g if c in E]]]); E.round(3).to_csv(HO+f'episodes_v{n}.csv',index=False)
    # daily table of parts in share of E at the start of the day
    e=X.L.div(X.E[:-1],axis=0); lay=S.mean(1); D={}
    prev=0*r6
    for k_,nm in enumerate(BL): D['btc: '+nm]=(.5*(lay[k_]-prev)*r6).reshape(-1,4).sum(1); prev=lay[k_]
    D['btc: account zone']=e.btc.values-sum(D.values()); prev=0; g0=0
    for k_,nm in enumerate(GLN): D['gold: '+nm]=.5*(G[k_]-prev)*rg; prev=G[k_]; g0=g0+D['gold: '+nm]
    D['gold: account zone']=e.gold.values-g0
    for c in ['crash','cost','funding','interest','fees']: D[c]=e[c].values
    D=pd.DataFrame(D,DAYS); assert abs(D.sum(1)-(X.E[1:]/X.E[:-1]-1)).max()<1e-9; D.to_parquet(f'/tmp/ac_history/parts_v{n}.parquet')
    # cause of each bitcoin / gold day: shock, give-back of a trade that had been well up, trade never well up
    reached=np.zeros(ND,bool)
    for a,z in EP:
        up=np.maximum.accumulate(p[a:z+1]/p[a]-1)>=dv[a//4]*10**.5; f=np.flatnonzero(up)
        if len(f): reached[(a+f[0])//4:(z-1)//4+1]=True
    gs=np.abs(rg)>2.5*np.nan_to_num(np.r_[.01,vg[:-1]],nan=.01); gr=np.zeros(ND,bool)
    for a,z in spells(gH>0):
        up=np.maximum.accumulate(gp[a:z+1]/gp[a]-1)>=np.nan_to_num(vg[a-1] if a else .01,nan=.01)*10**.5; f=np.flatnonzero(up)
        if len(f): gr[a+f[0]:z]=True
    strat=[c for c in D if (c.startswith('btc') or c.startswith('gold')) and not any(s in c for s in('band','cap','zone'))]; bt=D[[c for c in strat if c[0]=='b']].sum(1).values; gt=D[[c for c in strat if c[0]=='g']].sum(1).values
    CA={'missing information (shock days)':bt*shock+gt*gs,'strategy itself (give-back of a trend)':bt*(~shock&reached)+gt*(~gs&gr),'market conditions (trend never came)':bt*(~shock&~reached)+gt*(~gs&~gr)}; CA=pd.DataFrame(CA,DAYS); CA['implementation (costs, band, cap, zone, fees, interest, funding)']=D.sum(1)-CA.sum(1)-D.crash; CA['crash orders']=D.crash; CA.to_parquet(f'/tmp/ac_history/causes_v{n}.parquet')
    # falls
    En=X.E[T0:]; F=[]; hi=0; i=1
    while i<len(En):
        if En[i]>=En[hi]: hi=i; i+=1; continue
        j=i
        while j<len(En) and En[j]<En[hi]: j+=1
        lo=hi+int(np.argmin(En[hi:j])); dep=1-En[lo]/En[hi]
        if dep>=.04:
            s=slice(T0+hi,T0+lo); w=X.E[:-1][s]/En[hi]; pts=100*(D.iloc[s].mul(w,axis=0)).sum(); cs=100*(CA.iloc[s].mul(w,axis=0)).sum(); a=4*(T0+hi); z=4*(T0+lo); hb=H.mean(0); h0=hb[a]; cut=next((x for x in range(a,z) if hb[x]<.5*h0),z) if h0>0 else a; before=100*(.5*hb[a:cut]*r6[a:cut]).sum(); epn=len(set(epi[a:z])-{-1}); act=[c for c in('brake','200-day rule') if pts.get('btc: '+c,0)>.25]; d0=T0+hi; m200=pd.Series(p6[::4]).rolling(200).mean().values
            warn=dict(price_40pct_over_200d=p6[4*d0]/m200[d0]-1>.4,size_big=h0>.6 or gH[d0]>.8 and h0>.4,trend_90d_strong=p6[4*d0]/p6[4*(d0-90)]-1>.5 if d0>90 else False,swing_high=dv[d0]>np.median(dv[max(d0-365,0):d0+1])*1.25,funding_over_20pct=bool(FN[d0]>.20)); 
            F.append(dict(version=n,high=str((DAYS[0]+pd.Timedelta(days=T0+hi)).date()),low=str((DAYS[0]+pd.Timedelta(days=T0+lo)).date()),back=str((DAYS[0]+pd.Timedelta(days=T0+j)).date()) if j<len(En) else 'not yet',fall=100*dep,days_down=lo-hi,episodes=epn,btc_size_at_high=h0,gold_size_at_high=gH[d0],btc_move_pct=100*(p[z]/p[a]-1),gold_move_pct=100*(gp[T0+lo]/gp[T0+hi]-1),**{'part '+c:v for c,v in pts.items()},**{'cause '+c:v for c,v in cs.items()},check=pts.sum()+100*dep,main_cause=cs.idxmin(),loss_before_size_was_halved=before,days_until_halved=(cut-a)/4,share_cost=-pts.cost/dep/100,warnings_on=';'.join(c for c,v in warn.items() if v)))
        hi=j; i=j+1
    F=pd.DataFrame(F).sort_values('fall',ascending=False); F.round(2).to_csv(HO+f'falls_v{n}.csv',index=False)
    # rises
    pdz=p6[::4]; W=[]
    hb=np.r_[[x for x in lay]]; zone=D['btc: account zone'].values
    for lo,hi in legs(pdz[T0:],.10,.10):
        lo+=T0; hi+=T0; z=slice(4*lo,4*hi); full=50*r6[z].sum(); o=dict(version=n,low=str(DAYS[lo].date()),high=str(DAYS[hi].date()),rise_pct=100*(pdz[hi]/pdz[lo]-1),days=hi-lo,full_half=full); late=0; early=0; dl=[]
        for h in range(4):
            x=H[h,z]; f=np.flatnonzero(x>0); f0=f[0] if len(f) else 4*(hi-lo); off=.125*(1-S[0,h,z])*r6[z]; late+=100*off[:f0].sum(); early+=100*off[f0:].sum(); dl.append(f0/4)
        o.update(late=late,out_early=early,size=100*(.5*(lay[0]-lay[1])[z]*r6[z]).sum(),rule200=100*(.5*(lay[1]-lay[2])[z]*r6[z]).sum(),brake=100*(.5*(lay[2]-lay[3])[z]*r6[z]).sum(),cap=100*(.5*(lay[3]-lay[4])[z]*r6[z]).sum(),band=100*(.5*(lay[4]-lay[5])[z]*r6[z]).sum(),zone=-100*zone[lo:hi].sum()); o['got']=full-sum(o[c] for c in('late','out_early','size','rule200','brake','cap','band','zone')); o['share']=o['got']/full; o['missed']=o['share']<.5; o['wait_days']=np.mean(dl); o['main']=max(('late','out_early','size','rule200','brake','cap','band','zone'),key=lambda c:o[c]); W.append(o)
    W=pd.DataFrame(W); W.round(3).to_csv(HO+f'rises_v{n}.csv',index=False)
    rec=dict(ledger={c:100*e[c][T0:].sum() for c in LINES},trades=dict(btc=TB[TB.book!='gold'].points.sum(),gold=TB[TB.book=='gold'].points.sum()),btc_costs=TB[TB.book!='gold'].costs.sum(),gold_costs=TB[TB.book=='gold'].costs.sum()); return TB,E,F,W,D,CA,rec
f=rd('/tmp/ext/binance_btcusdt_funding.csv').iloc[:,0]; FN=(f.groupby(f.index.floor('D')).sum()*365).rolling(7).mean().shift(1).reindex(DAYS).values
if __name__=='__main__':
    pd.set_option('display.width',250,'display.max_columns',60,'display.max_rows',200); RC={}
    for n in VER:
        TB,E,F,W,D,CA,rec=main(n); RC[n]=rec; print('==== version',n,rec); B=E[E.part=='bitcoin']; g=E[E.part=='gold']
        print('bitcoin episodes',len(B),'won',(B.points>0).sum(),'sum',B.points.sum(),'win',B.points[B.points>0].sum(),'loss',B.points[B.points<0].sum(),'top10',B.points.nlargest(10).sum(),'gold',len(g),(g.points>0).sum(),g.points.sum())
        print(pd.concat([B,g]).nlargest(12,'points')[['episode','entry','exit','days','points','given_back','shock_points','state_strength','swing_pct','dist_200d_pct','avg_size']].round(2).to_string()); print(B.nsmallest(10,'points')[['episode','entry','exit','days','points','worst_point','shock_points','reached_profit','state_strength','dist_200d_pct','swing_pct']].round(2).to_string())
        fp=[c for c in F if c.startswith('part')]; fc=[c for c in F if c.startswith('cause')]; print(F[['high','low','back','fall','days_down','episodes','btc_size_at_high','loss_before_size_was_halved','days_until_halved','main_cause','warnings_on']].round(2).to_string()); print('falls',len(F),F.fall.sum(),'check',F.check.abs().max()); print(F[fp].sum().round(1).to_string()); print(F[fc].sum().round(1).to_string()); print(F.main_cause.value_counts())
        print('rises',len(W),'missed',W.missed.sum()); q=['full_half','got','late','out_early','size','rule200','brake','cap','band','zone']; print(pd.DataFrame({'all':W[q].sum(),'missed':W[W.missed][q].sum(),'over50':W[W.rise_pct>50][q].sum()}).round(1).T.to_string(),W[W.missed].main.value_counts().to_dict(),'wait',W.wait_days.median())
        print((100*D[T0:].sum()/YR).round(2).to_string())
        print('causes all days',(100*CA[T0:].sum()/YR).round(2).to_dict()); print('by trade length',TB[TB.book!='gold'].groupby(pd.cut(TB.days,[0,2,5,10,30,60,999])).points.agg(['size','sum']).round(1).T.to_string())
    save_=json.dump(pl(RC),open(HO+'reconcile.json','w'),indent=1)
