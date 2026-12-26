"""clues that looked useful, on ten coins and 152 other markets where they were not chosen (30-day rule at daily closes)"""
from lib import *
M=world(); rng=np.random.default_rng(7); c=M.g.reindex(pd.date_range(M.g.index[0],DAYS[-1])).ffill(); GT=(c.rolling(50).mean()/c.rolling(200).mean()-1).shift(1)
co=cut(pd.read_parquet('/tmp/e8/raw/trend/coins_daily.parquet')); y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet'); y=y[(y.kind=='other')|(y.m=='SI=F')]; y['date']=pd.to_datetime(y.date.values).normalize(); assert y.date.max()<END
BT=pd.Series(M.p[::24][:-1],DAYS)
MK={'coin '+k:co[k].dropna() for k in co}|{'BTC':BT}
for k,g in y.groupby('m'): s=g.set_index('date').sort_index(); s=(s.adj if k.isupper() and not any(z in k for z in '=^') else s.c).dropna(); s=s[~s.index.duplicated()]; MK['other '+k]=s[s>0]
def prep(s,coin):
    q=s.values; n=len(q); v=evol(q); r=np.r_[q[1:]/q[:-1]-1,np.nan]; on=np.zeros(n,bool); on[30:]=q[30:]>q[:-30]; L=lambda k:np.r_[np.full(k,np.nan),q[:-k]] if n>k else np.full(n,np.nan); m=pd.Series(q).rolling(200).mean().values; z=r/v; z=np.clip(np.where(np.isfinite(z),z,np.nan),-10,10)
    age=np.zeros(n); low=np.array([np.nan if i<30 else 30-np.argmin(q[i-30:i+1]) for i in range(n)],float); vl=np.r_[np.full(20,np.nan),v[:-20]] if n>20 else np.full(n,np.nan); X=dict(swing_change=v/vl,move_90d=(q/L(90)-1)/(v*90**.5),above_200d=q/m-1,strength_30d=(q/L(30)-1)/(v*30**.5),gold_trend=GT.reindex(s.index,method='ffill').values,since_30d_low=low); prev=np.full(n,np.nan); last=np.nan
    sp=spells(on)
    for a,b in sp: prev[a]=last; last=np.nansum(r[a:b]/v[a]*(1/30**.5))
    X['previous_result']=prev; return on,sp,z,X
def flag(on,sp,X,side,entry,need):
    """past-only border: worst third of the clue's own earlier values"""
    n=len(X); f=np.full(n,np.nan)
    if entry:
        hist=[]; held=0
        for a,b in sp:
            if held>=need and len(hist)>=10 and X[a]==X[a]: q=np.quantile(hist,[1/3,2/3]); f[a:b]=X[a]>=q[1] if side>0 else X[a]<=q[0]
            if X[a]==X[a]: hist.append(X[a])
            held+=b-a
        return f
    ix=np.flatnonzero(on&(X==X)); x=pd.Series(X[ix]); q=x.expanding(need).quantile(2/3 if side>0 else 1/3).shift(1).values; ok=q==q; f[ix[ok]]=(x.values>=q)[ok] if side>0 else (x.values<=q)[ok]; return f
def stat(names,clue,side,entry,PR):
    """Sharpe a year of flagged less unflagged held days; blocks of 91 days"""
    t0=T('1985-01-01'); nb=(END-t0).days//91+1; Z=np.zeros((len(names),nb,4)); ann=[]
    for i,k in enumerate(names):
        s=MK[k]; on,sp,z,X=PR[k]; f=flag(on,sp,X[clue],side,entry,150 if k[:5]!='other' else 250); ok=(f==f)&(z==z)&on; bl=((s.index-t0).days//91).values
        for g,(a,b) in ((1,(0,1)),(0,(2,3))): w=ok&(f==g); np.add.at(Z[i,:,a],bl[w],z[w]); np.add.at(Z[i,:,b],bl[w],1)
        ann.append((365 if k[:5]!='other' else 252)**.5)
    ann=np.array(ann); 
    def d(S):
        with np.errstate(all='ignore'): x=(S[:,0]/S[:,1]-S[:,2]/S[:,3])*ann
        x[(S[:,1]<30)|(S[:,3]<30)]=np.nan; return np.nanmean(x),x
    a,x=d(Z.sum(1)); live=np.flatnonzero(Z[:,:,[1,3]].sum((0,2))>0); bs=[d(Z[:,rng.choice(live,len(live))].sum(1))[0] for _ in range(1000)]; se=np.nanstd(bs); return dict(clue=clue,when='entry' if entry else 'during',bad_side='high' if side>0 else 'low',markets=int((x==x).sum()),diff=a,err=se,t=a/se,share_right=float(np.nanmean(x[x==x]<0)),detectable=2.49*se,days=int(Z[:,:,[1,3]].sum()))
if __name__=='__main__':
    PR={k:prep(s,k[:5]!='other') for k,s in MK.items()}; coins=[k for k in MK if k.startswith('coin')]; oth=[k for k in MK if k.startswith('other')]; print(len(coins),len(oth)); R=[]
    # side: set from Bitcoin, all eras together (h2: see sides.csv)
    for clue,side,entry in json.load(open('/home/user/mint/research/academy/history/out/sides.json')):
        for g,ns in (('Bitcoin (where chosen)',['BTC']),('ten coins',coins),('other markets',oth)): R.append(dict(group=g,**stat(ns,clue,side,entry,PR)))
    R=pd.DataFrame(R); R.round(3).to_csv(HO+'transfer.csv',index=False); print(R.round(2).to_string())
