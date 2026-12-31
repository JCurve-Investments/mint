"""(d) learning the swing from hourly moves. python3 swing.py why | build | show"""
import sys; sys.dont_write_bytecode=True; sys.path[:0]=['/home/user/mint/research/six/learner']
from shares import *; import warnings; warnings.filterwarnings('ignore')
NINE=['ADA','AVAX','BCH','DOGE','DOT','LINK','LTC','SOL','XRP']; HL=(5,10,20,60); FILE='/tmp/six_swing.pkl'
@njit(cache=True)
def learn(rv,cand,a):
    """rv: sum of 24 squared hourly moves of the day; cand n x m: forecasts of it known at the day's start. Weights by past log-loss of hourly moves"""
    n,m=cand.shape; w=np.ones(m)/m; o=np.zeros(n); W=np.zeros((n,m))
    for t in range(n):
        o[t]=(w*cand[t]).sum(); W[t]=w; l=np.zeros(m)
        for i in range(m): l[i]=-.5*(24*np.log(cand[t,i])+24*rv[t]/cand[t,i])
        w=w*np.exp(l-l.max()); w/=w.sum(); w=(1-a)*w+a/m
    return o,W
def swings(c,off):
    """c: hourly closes. Days begin at hour off. Row t: known at the start of day t"""
    x=c[c.index.hour==off].index; c=c[x[0]:x[-1]]; q=c.values[::24].astype(float); r=np.diff(np.log(c.values.astype(float))); n=len(q)-1; rv=(r[:n*24].reshape(n,24)**2).sum(1)+1e-8; d=q[1:]/q[:-1]-1
    fr=np.r_[np.nan,pd.Series(d*d).ewm(halflife=20,adjust=False).mean().values[:-1]]                                              # E1's own measure, squared
    H=[np.r_[np.nan,pd.Series(rv).ewm(halflife=h,adjust=True).mean().values[:-1]] for h in HL]
    ra=np.r_[np.nan,(pd.Series(d*d).clip(upper=pd.Series(d*d).expanding(30).quantile(.99)).expanding(60).sum()/pd.Series(rv).expanding(60).sum()).values[:-1]]; ra=np.clip(ra,.3,2.)
    cand=np.c_[np.array(H).T,fr/ra]; k=70; o=np.full(n,np.nan); W=np.full((n,5),np.nan); o[k:],W[k:]=learn(rv[k:],np.maximum(cand[k:],1e-7),1/365)
    return pd.DataFrame(dict(d=d,rv=rv,ra=ra,fr=np.sqrt(fr),ln=np.sqrt(o*ra),q10=np.sqrt(H[1]*ra),**{f'w{i}':W[:,i] for i in range(5)}),index=c.index[::24][:n])
def coin(k,c):
    c=c[c.index>=c.index[c.index.hour==0][0]]; S=[swings(c,h) for h in(0,6,12,18)]; p=c.values[::6].astype(float); n=(len(p)-1)//4*4; p=p[:n+1]; dd_=c.index[::24][:n//4]
    ir=TB.reindex(dd_,method='ffill').fillna(.02).values; W=dict(asset='btc',p=p,lo=np.ones(n),ir=ir,fund=ir*0,hurt=np.ones(n),stop=np.zeros(n,bool),fail=None); R={}
    def sz(kind):
        def f(h,vv):
            s=S[h].reindex(c.index[h*6::24][:len(vv)]); l=s.ln.fillna(pd.Series(vv,s.index)).values
            return vv if kind=='frozen' else l if kind=='learner' else np.where(l>1.25*vv,l,vv)
        return f
    for kd in('frozen','learner','limit'): w,V=eng6(W,L5,sz(kd)); R[kd]=one(W,w,V)[0]; R['h_'+kd]=w.reshape(-1,4).mean(1)
    D=pd.DataFrame(R,index=dd_); D['ir']=ir/365; return D.join(S[0].reindex(dd_)).iloc[250:]
TB=pd.to_numeric(pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce')[:'2025-06-30'].dropna()/100
def load():
    h=pd.read_parquet('/tmp/bk/um/h.parquet',columns=['t','c','s']); h=h[h.t<END]; h['s']=h.s.astype(str); h=h[h.s.str.endswith('USDT')]; O={}
    for s,g in h.groupby('s'):
        k=s[:-4]; 
        if len(g)<24*900 or k in('BTC','BTCDOM','DEFI','USDC','PAXG','XAU','BTCST'): continue
        c=g.drop_duplicates('t').set_index('t').c.sort_index(); c=c[c>0]; c=c.reindex(pd.date_range(c.index[0],c.index[-1],freq='h')).ffill()
        if (c/c.shift(24)-1).abs().max()>12 or (c.diff()==0).mean()>.3: continue
        O[k]=c
    b=pd.read_csv('/tmp/ext/coinbase_btcusd_1h.csv',parse_dates=['open_time']).set_index('open_time').close.sort_index(); b.index=b.index+pd.Timedelta('1h'); b=b[b.index<END]; b=b[~b.index.duplicated()]; O['BTC']=b.reindex(pd.date_range(b.index[0],b.index[-1],freq='h')).ffill(); return O
if __name__=='__main__':
    if sys.argv[1]=='build':
        C=load(); O={k:coin(k,c) for k,c in C.items()}; pickle.dump(O,open(FILE,'wb')); print(len(O),'coins')
    O=pickle.load(open(FILE,'rb'))
    if sys.argv[1]=='why':
        D=pd.concat([O[k].assign(k=k) for k in NINE]); D=D[D.h_frozen>.02]; D['z']=D.ln/D.fr; D['p']=(D.frozen-D.ir)*365*100; D['u']=D.d/D.fr
        D['b']=pd.cut(D.z,[0,.7,.85,1,1.25,1.6,9]); g=D.groupby('b'); print('nine seen coins, days with a trend on, by learner swing / frozen swing\n',pd.DataFrame(dict(days=g.size(),holding=g.h_frozen.mean(),engine_a_year=g.p.mean(),err=g.p.std()/g.size()**.5,move_in_frozen_swings=g.u.mean(),err2=g.u.std()/g.size()**.5,real_swing_over_frozen=g.u.std(),ratio_a_year=g.p.mean()/g.p.std()*365**.5)).round(2).to_string())
        for k in('learner','limit'): 
            T=pd.concat([(O[c][k]-O[c].ir) for c in NINE],axis=1).std()/pd.concat([(O[c].frozen-O[c].ir) for c in NINE],axis=1).std(); print(k,'swing of the book against frozen',T.mean().round(2))
        for k in('learner',):
            q=[]
            for c in NINE:
                x=O[c]; y=x.learner-x.ir; f=x.frozen-x.ir; u=f.std()/y.std(); dh=u*x.h_learner-x.h_frozen; g=(u*y-f)*36500; q.append([g[dh>.05].sum()/len(x),g[dh<-.05].sum()/len(x),g[dh.abs()<=.05].sum()/len(x)])
            print('learner as size, nine coins, gain a year at equal swing, from days when it holds more / less / the same:',np.mean(q,0).round(2))
    if sys.argv[1]=='show':
        from markets import dd
        T=pd.Timestamp; nm=[k for k in sorted(O) if k not in NINE+['BTC']]; e=lambda z:f'{z.mean():+.3f} ({z.std()/len(z)**.5:.3f})'; hb=lambda i:i.year.astype(str)+np.where(i.month<7,'a','b')
        for lab,ks,a,b in(('Bitcoin','BTC',T('2016-07-01'),END),('nine',NINE,T('2020'),END),('other coins to 2022',nm,T('2020'),T('2023')),('EXAM other coins 2023 on',nm,T('2023'),END)):
            ks=[ks] if isinstance(ks,str) else ks; Q=[]; M=[]; F=[]; L=[]
            for k in ks:
                x=O[k]; dead=((x.rv<1e-7).rolling(10).sum()==10)&(x.index>=T('2020')); x=x[:dead.idxmax()].iloc[:-1] if dead.any() else x; x=x[(x.index>=a)&(x.index<b)].dropna()
                if len(x)<365: continue
                r=np.log1p(x.d); s=hb(x.index); f=pd.DataFrame(dict(q=s)); 
                for n,v in(('ln',x.ln),('q10',x.q10)):
                    f['ll_'+n]=(-.5*(2*np.log(v)+r**2/v**2)+.5*(2*np.log(x.fr)+r**2/x.fr**2)).values; f['ql_'+n]=((2*np.log(x.fr)-np.log(x.ra)+x.rv*x.ra/x.fr**2)-(2*np.log(v)-np.log(x.ra)+x.rv*x.ra/v**2)).values
                Q.append(f.assign(k=k)); 
                # loss lines: empirical quantile of past standardised moves (known), 250 days at least
                full=O[k][:x.index[-1]].dropna(); L1={'k':k}
                for n,v in(('fr',full.fr),('ln',full.ln)):
                    z=np.log1p(full.d)/v
                    for p_ in(.05,.01):
                        qn=z.expanding(250).quantile(p_).shift(1); ok=qn.notna()&(full.index>=a)&(full.index<b); L1[f'{n}{p_}']=(z<qn)[ok].mean()*100; y=np.log1p(full.d)[ok]; l=(qn*v)[ok]; L1[f'loss_{n}{p_}']=((p_-(y<l))*(y-l)).mean()*1e4
                        hi=(v>v.rolling(250).quantile(.8)); L1[f'{n}{p_} storm']=(z<qn)[ok&hi].mean()*100
                L.append(L1)
                y0=x.frozen-x.ir
                for n in('learner','limit'):
                    y=x[n]-x.ir; u=y0.std()/y.std(); g=pd.DataFrame(dict(q=s,yr=x.index.year,g=(u*y-y0)*100)); M.append(g.groupby('q').g.sum().rename_axis('q').reset_index().assign(k=k,f=n)); R0,R1=x.frozen.values,(x.ir+u*y).values; yr=x.index.year.values; F.append(dict(k=k,f=n,u=u,yearly=np.mean([dd(R1[yr==j]) for j in set(yr)])/np.mean([dd(R0[yr==j]) for j in set(yr)]),whole=dd(R1)/dd(R0),plainfall=dd(x[n].values)/dd(R0)))
            if not Q: continue
            Q=pd.concat(Q); M=pd.concat(M); F=pd.DataFrame(F); print('\n==',lab,'coins',Q.k.nunique(),'half years',Q.q.nunique()); g=Q.groupby('q')[['ll_ln','ql_ln','ll_q10','ql_q10']].mean(); print('gain in log loss, learner',e(g.ll_ln),' QLIKE',e(g.ql_ln),'| plain hourly 10 days: log loss',e(g.ll_q10),'QLIKE',e(g.ql_q10),'| coins better',(Q.groupby('k').ql_ln.mean()>0).mean().round(2))
            for n in('learner','limit'): z=M[M.f==n].groupby('q').g.mean()*2; f=F[F.f==n]; print(n,'gain a year at equal swing',e(z),'coins up',(M[M.f==n].groupby('k').g.sum()>0).mean().round(2),'| typical yearly fall ratio',f.yearly.median().round(3),'worst fall ratio',f.whole.median().round(3),'swing before levelling',(1/f.u).median().round(2))
            print('days beyond the line %',pd.DataFrame(L).drop(columns='k').mean().round(2).to_dict()); l=pd.DataFrame(L); print('line loss better on share of coins',[(l[f'loss_ln{p}']<l[f'loss_fr{p}']).mean().round(2) for p in(.05,.01)])
            W=pd.concat([O[k][[f'w{i}' for i in range(5)]][a:b] for k in ks]).mean().round(2).tolist(); print('mean weight on 5,10,20,60 days hourly, frozen',W)
