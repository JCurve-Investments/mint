"""Own rebuild of the slow clues, MIX3 and AGREE-1 from the words of PLAN.md and RULE.md."""
import numpy as np,pandas as pd,json,os
D='/home/user/w/data/r3/macro/';RUN='/home/user/w/run/r3/macro/';MY='/home/user/w/run/r3/rev_minds/';E=pd.Timestamp('2025-07-01');C=pd.bdate_range('1985-01-01','2025-06-30');O={}
fr=lambda s:(lambda x:x[x.index<E].dropna())(pd.to_numeric(pd.read_csv(f'{D}fred/{s}.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce'))
def pz(x,k): return (x/((x**2).expanding(k).mean()**.5).shift(1)).clip(-2,2)/2
def nyday(t,hour=None): t=pd.DatetimeIndex(t).tz_convert('America/New_York');d=t.tz_localize(None).normalize();return d+pd.offsets.BDay(0)
def A1(extra=0):
    s=pd.read_parquet(D+'lib_unpack/spf.parquet');P=s[s.series_id.isin(['spf.RGDP','spf.CPI','spf.TBILL'])].pivot_table(index='release_time_utc',columns=['series_id','quarters_ahead'],values='value').sort_index();L=P.shift(1);g=lambda X,a,b:100*np.log(X['spf.RGDP'][b]/X['spf.RGDP'][a])
    x=pd.DataFrame(dict(G=g(P,0,3)-g(L,1,4),I=sum(P['spf.CPI'][j]-L['spf.CPI'][j+1] for j in(1,2,3))/3,B=sum(P['spf.TBILL'][j]-L['spf.TBILL'][j+1] for j in(1,2,3))/3)).iloc[1:];x.index=nyday(x.index)+pd.offsets.BDay(extra);z=x.apply(lambda c:pz(c,8));return z.reindex(C.union(z.index)).ffill(limit=75).reindex(C)
SER=dict(PAYEMS=('G','d',1,1),UNRATE=('G','d',-1,1),ICSA=('G','l',-1,.5),RSAFS=('G','l',1,1),INDPRO=('G','l',1,1),HOUST=('G','l',1,1),DGORDER=('G','l',1,1),UMCSENT=('G','d',1,1),JTSJOL=('G','l',1,1),CPILFESL=('I','l',1,1),PCEPILFE=('I','l',1,1),PPIFIS=('I','l',1,1),CES0500000003=('I','l',1,1))
def A3():
    T={'G':pd.Series(0.,pd.date_range(C[0],C[-1])),'I':pd.Series(0.,pd.date_range(C[0],C[-1]))}
    for n,(k,f,sg,w) in SER.items():
        a=pd.read_parquet(D+f'lib_unpack/alfred_{n}.parquet').sort_values(['release_time_utc','event_time']);known={};v=[];tt=[]
        for t,g in a.groupby('release_time_utc'):
            known.update(zip(g.event_time,g.value));q=g[g.first_print]
            if len(q)==0: continue
            e=q.event_time.max();pr=[x for x in known if x<e]
            if pr: p=known[max(pr)];v.append(100*np.log(known[e]/p) if f=='l' else known[e]-p);tt.append(t)
        v=np.array(v);m=np.full(len(v),np.nan);z=m.copy()
        for i in range(24,len(v)):
            h=v[max(0,i-60):i];h=np.clip(h,*np.percentile(h,[5,95]));x,y=h[:-1],h[1:];b=np.cov(x,y,bias=True)[0,1]/(x.var()+.1*h.var()+1e-12);m[i]=v[i]-y.mean()-b*(np.clip(v[i-1],h.min(),h.max())-x.mean());old=m[24:i][-60:]
            if len(old)>=12: sd=np.sqrt(np.mean(np.clip(old,*np.percentile(old,[2,98]))**2));z[i]=np.clip(sg*m[i]/sd,-3,3)
        s=pd.Series(z,nyday(tt)).dropna()*w;T[k]=T[k].add(s.groupby(level=0).sum(),fill_value=0)
    o={}
    for k,x in T.items(): y=x.ewm(halflife=30,adjust=False).mean();o[k]=pz(y[x.ne(0).idxmax():].reindex(C),250)
    return pd.DataFrame(o)
def nw(x,L):
    x=np.asarray(x,float);x=x[np.isfinite(x)];e=x-x.mean();s=e@e
    for l in range(1,L+1): s+=2*(1-l/(L+1))*(e[l:]@e[:-l])
    return x.mean(),np.sqrt(s)/len(x)
def bsharpe(x,L=250,B=4000,seed=5):
    v=x.dropna().values;n=len(v);g=np.random.default_rng(seed);i=(g.integers(0,n,(B,n//L+1))[:,:,None]+np.arange(L))%n;f=lambda q:q.mean(-1)/q.std(-1)*252**.5;return round(float(f(v)),2),round(float(f(v[i.reshape(B,-1)]).std()),2)
if __name__=='__main__':
    a1,a3=A1(),A3();us2=fr('DGS2').reindex(C).ffill(limit=10);u=pz(us2-us2.shift(260),750);pd.concat(dict(a1=a1,a3=a3,u=u.to_frame('u')),axis=1).to_pickle(MY+'clues.pkl')
    # compare with the team's clue of the S&P 500
    for n,x in {'A1':(a1.G-a1.I)/2,'A3':(a3.G-a3.I.fillna(0))/2}.items(): s=pd.read_parquet(RUN+f'S_{n}.parquet')['^GSPC'];O[f'link of my {n} clue with theirs']=round(float(s.corr(x)),3)
    print(O)
    # MIX3 with my clues, my book
    R=pd.read_parquet(RUN+'R.parquet');m=pd.read_parquet(RUN+'meta.parquet');cl,K=m.C,m.K;R.loc[:'1994-12-31','^BVSP']=np.nan
    import sys;sys.path.insert(0,'/home/user/w/r/research/grand3/macro/code');src=open('/home/user/w/r/research/grand3/macro/code/mk.py').read();ns={};exec([l for l in src.split('\n') if l.startswith('IDX =')][0]+'\n'+[l for l in src.split('\n') if l.startswith('FX =')][0],ns);IDX,FX=ns['IDX'],ns['FX'];IND=['CL=F','NG=F','HO=F','RB=F','HG=F','PL=F','PA=F'];PM=['GC=F','SI=F']
    def loc(c):
        s=fr(f'IR3TIB01{c}M156N')
        if c=='JP': o=fr('IRSTCI01JPM156N');s=pd.concat([o[o.index<s.index[0]],s])
        d=s.diff(12).dropna();d.index=(d.index+pd.DateOffset(months=2));return d.reindex(C.union(d.index)).ffill(limit=66).reindex(C)      # month m from the first day of m+2
    usd=loc('US');S={k:{} for k in('A1','A2','A3')}
    for x in R:
        c=cl[x]
        for k,z,go in(('A1',a1,(a1.I-a1.B)/2),('A3',a3.assign(I=a3.I.fillna(0)),-a3.G)): S[k][x]=-(z.G+z.I)/2 if c in('bond','fx') else (z.G-z.I)/2 if c=='index' else go if x in PM else (z.G+z.I)/2 if x in IND else 0*z.G
        S['A2'][x]=-u if c=='bond' or x in PM else (-pz(loc(IDX[x]).clip(-6,6),750) if IDX[x] else np.nan*u) if c=='index' else (pz((loc(FX[x][2])-usd).clip(-6,6),750) if FX[x][2] else np.nan*u) if c=='fx' else 0*u
    v=((R.clip(-.25,.25)**2).ewm(halflife=40,min_periods=60,ignore_na=True).mean()**.5)*252**.5
    def book(Z,lag=2,cost=1.):
        W=(Z*.10/v.clip(lower=.01)).clip(-10,10).where(R.notna());W=W[C.dayofweek==4].reindex(C).ffill(limit=6).fillna(0).shift(lag).fillna(0);n=W*R.fillna(0)-cost*W.diff().abs().fillna(0)*K;o={}
        on=(Z.notna()&R.notna()&v.notna()).shift(lag,fill_value=False)
        for c in cl.unique():
            q=[x for x in R if cl[x]==c];b=(n[q].sum(axis=1)/on[q].sum(axis=1).clip(lower=1));act=W[q].abs().sum(axis=1)>0;s=(b.where(act)**2).ewm(halflife=250,min_periods=120,ignore_na=True).mean()**.5*252**.5;o[c]=(b*(.1/s).clip(upper=20).shift(2)).where(act.rolling(250,min_periods=1).max()>0)
        return pd.DataFrame(o)
    S={k:pd.DataFrame(x) for k,x in S.items()};BK={k:book(x) for k,x in S.items()};B=pd.DataFrame({k:x.mean(axis=1) for k,x in BK.items()});mix=B.mean(axis=1);T=pd.read_parquet(RUN+'books_a.parquet').mean(axis=1);O['link of my MIX3 with theirs since 2008']=round(float(mix['2008':].corr(T['2008':])),3)
    for k,x in {**{k:B[k] for k in B},'MIX3':mix}.items(): O[f'{k}: Sharpe (error, blocks of a year) since 2008; before; without 2008 and 2022']=[bsharpe(x['2008':]),bsharpe(x[:'2007'].dropna()),bsharpe(x['2008':][~x['2008':].index.year.isin([2008,2022])])[0]]
    O['MIX3 since 2008 without its one best year']=bsharpe(mix['2008':][mix['2008':].index.year!=mix['2008':].groupby(mix['2008':].index.year).sum().idxmax()])[0];y=mix['2008':].groupby(mix['2008':].index.year).sum()*100;O['MIX3 by year']={int(a):round(float(b),1) for a,b in y.items()};O['MIX3 years: mean, error, t']=[round(float(y[:-1].mean()),2),round(float(y[:-1].std()/len(y[:-1])**.5),2)]
    O['MIX3 since 2008, double cost']=bsharpe(pd.DataFrame({k:book(x,cost=2.).mean(axis=1) for k,x in S.items()}).mean(axis=1)['2008':]);O['MIX3 with trade a week later']=bsharpe(pd.DataFrame({k:book(x,lag=7).mean(axis=1) for k,x in S.items()}).mean(axis=1)['2008':])
    mix.to_frame('mix').to_pickle(MY+'mix.pkl');print(json.dumps(O,indent=0));json.dump(O,open('../out/macro_mix.json','w'),indent=1)
