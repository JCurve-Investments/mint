"""Question S: profit in volatility points of one option a session, each cell. python3 -I cells.py early|late"""
import sys; sys.path.insert(0,'/home/user/mint/research/doors/options'); sys.dont_write_bytecode=True
from olib import *; import os
LEN={7:(4,11),30:(20,45),91:(60,135),182:(136,259),365:(260,430)}; ZS=[('P',-2.),('P',-1.),('P',-.5),('X',0.),('C',.5),('C',1.),('C',2.)]
def paths(P,S):
    A=P.atm.unstack(0).sort_index(); A=A.T.reindex(S.index).ffill(limit=10); return A          # session x expiry
def run(m,a,b):
    S,_=under(m); ix=S.index; P=pd.read_pickle(f'/tmp/optfull/p_{m}.pkl'); P=P[P.n>=4]; A=paths(P,S); sv=S.values; out=[]
    for y in range(a,b+1):
        f=f'/tmp/optfull/{m}.{y}.ok'
        if not os.path.exists(f): continue
        D=pd.read_parquet(f); D=D[(D.ask>D.bid)&(D.bid>0)].drop_duplicates(['date','expiration','strike','call']); p=P[P.index.get_level_values(0).year==y].reset_index(); p=p[p.expiration<=pd.Timestamp(f'{b}-12-31' if b<2025 else Z)]; sel=[]
        for L,(lo,hi) in LEN.items():
            q=p[(p.n>=lo)&(p.n<=hi)].copy(); q['g']=(q.n-L).abs(); q=q.sort_values(['date','g']).drop_duplicates('date'); q['L']=L; sel.append(q)
        q=pd.concat(sel); G=D.merge(q.drop(columns='g'),on=['date','expiration']); G['K']=G.strike.astype(float); G['z']=np.log(G.K/G.F)/(G.atm*G['T']**.5)
        for side,z0 in ZS:
            for cp in ((True,False) if side=='X' else ((side=='C'),)):
                g=G[G.call==cp].copy(); g['e']=(g.z-z0).abs(); g=g.sort_values(['date','L','e']).drop_duplicates(['date','L']); g=g[g.e<(.25 if z0 else .15)+(.1 if g is None else 0)]; g['cell']=f'{side}{z0:g}'; out.append(g.assign(mkt=m))
    O=pd.concat(out); K=O.K.values; F=O.F.values; T=O['T'].values; c=O.call.values; mid=((O.bid.astype(float)+O.ask)/2).values; iv=ivol(mid/O.df.values,F,K,T,c); O['iv']=iv; O=O[(iv>.02)&(iv<3)].copy()
    i0=ix.get_indexer(O.date); i1=np.searchsorted(ix.values,O.expiration.values,side='right')-1; ec=A.columns.get_indexer(O.expiration); Av=A.values; K=O.K.values; F=O.F.values; T=O['T'].values; c=O.call.values; iv=O.iv.values; r0=iv/O.atm.values; S0=O.S.values; pnl=np.zeros(len(O)); hc=np.zeros(len(O)); prev=np.zeros(len(O)); ft=F.copy(); rem=O.n.values.astype(float); days=ix.values.astype('datetime64[D]').astype(int); ed=O.expiration.values.astype('datetime64[D]').astype(int)
    for s in range(0,(i1-i0).max()):
        on=i0+s<i1; i=np.minimum(i0+s,i1); j=np.minimum(i+1,i1); v=Av[i,ec]; v=np.where(np.isfinite(v),v,O.atm.values)*r0; tr=np.maximum(ed-days[i],.5)/365; fn=sv[j]*(F/S0)**(np.maximum(ed-days[j],0)/365/T); fn=np.where(j==i1,sv[i1],fn); d=dl(ft,K,v,tr,c); pnl-=np.where(on,d*(fn-ft),0); hc+=np.where(on,np.abs(d-prev)*ft*1e-4,0); prev=np.where(on,d,prev); ft=np.where(on,fn,ft)
    hc+=np.abs(prev)*ft*1e-4; pay=np.where(c,np.maximum(ft-K,0),np.maximum(K-ft,0)); vg=vega(F,K,iv,T)/100; fee=.0065; df=O.df.values; g=pay+pnl
    O['mid_long']=(g-((O.bid.astype(float)+O.ask)/2).values/df)/vg; O['buy']=(g-(O.ask.values+fee)/df-hc)/vg; O['sell']=(-(g)+(O.bid.values-fee)/df-hc)/vg; O['hs']=(O.ask-O.bid).values/2/df/vg; O['buy2']=O.buy-O.hs; O['sell2']=O.sell-O.hs; O['sess']=i1-i0
    return O[['date','expiration','L','cell','call','K','F','S','n','atm','iv','z','bid','ask','mid_long','buy','sell','buy2','sell2','hs','sess','mkt']]
def table(o,col):
    """equal markets by session"""
    w=o.groupby(['L','cell','mkt','date'])[col].mean().unstack([0,1,2]); return w
BL={7:63,30:63,91:126,182:252,365:378}
def score(w,ses,n=2000):
    R=[]; 
    for L in LEN:
        for s,z in ZS:
            k=f'{s}{z:g}'
            try: x=w[L][k]
            except KeyError: continue
            x=x.reindex(ses); B=BL[L]; g=np.random.default_rng(5); st=g.integers(0,len(ses),(n,len(ses)//B+1)); ii=((st[:,:,None]+np.arange(B)).reshape(n,-1)[:,:len(ses)])%len(ses); v=x.values; a=np.nanmean([np.nanmean(v[:,j]) for j in range(v.shape[1])])
            bs_=np.nanmean(np.stack([np.nansum(np.nan_to_num(v[:,j])[ii],1)/np.maximum(np.isfinite(v[:,j])[ii].sum(1),1) for j in range(v.shape[1])]),0); R.append(dict(L=L,cell=k,mean=a,err=bs_.std(),t=a/bs_.std(),**{m:np.nanmean(x[m]) for m in x},N=int(x.notna().sum().sum())))
    return pd.DataFrame(R)
if __name__=='__main__':
    a,b=(2008,2016) if sys.argv[1]=='early' else (2017,2025); O=pd.concat([run(m,a,b) for m in('spy','iwm','qqq')]); O.to_pickle(f'/tmp/optfull/cells_{sys.argv[1]}.pkl'); ses=under('spy')[0][f'{a}-02':f'{b}'].index
    for c in('sell','buy'): r=score(table(O,c),ses); r.to_csv(f'/home/user/mint/research/doors/options/map_{sys.argv[1]}_{c}.csv',index=False); print('==',c); print(r.round(2).to_string())
    print(O.groupby(['L','cell'])[['hs','iv']].median().unstack(0).round(3).to_string())
