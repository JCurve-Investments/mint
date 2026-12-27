"""V2-V3: the option forecast of tomorrow's Bitcoin movement sets the depth of the crash orders. usage: t2.py b o (spent, rehearsal) | c d (test)"""
from lib import *
sys.path.append('/home/user/w/r/research/grand3/crash/code')
def fore():
    h=pd.read_parquet('/home/user/w/data/p226c2/news/btc1h.parquet');h=h[h.index<END];r=np.log(h.c).diff();v=np.log((r**2).groupby(r.index.floor('D')).sum()**.5);v=v[np.isfinite(v)&(r.groupby(r.index.floor('D')).count()>=20)]
    ix=pd.date_range('2018-01-01',Z);v=v.reindex(ix);iv=pd.read_csv('/home/user/w/data/raw/btc_atm_iv_1d.csv',index_col=0,parse_dates=True).atm_iv_1d_ann;iv=np.log(iv.reindex(ix).ffill(limit=3)/365**.5)       # dated d: traded before 00:00 of day d
    X=pd.DataFrame(dict(d=v.shift(1),w=v.shift(1).rolling(7,min_periods=5).mean(),m=v.shift(1).rolling(30,min_periods=20).mean(),near=iv,y=v));z=X.dropna();P={k:pd.Series(np.nan,ix) for k in('past','opt')}
    for Q in pd.date_range('2019-10-01',END,freq='QS'):
        tr=z[z.index<Q-DAY];te=X[(X.index>=Q)&(X.index<Q+pd.DateOffset(months=3))].dropna(subset=['d','w','m','near'])
        for k,c in(('past',['d','w','m']),('opt',['d','w','m','near'])):
            M_=np.c_[np.ones(len(tr)),tr[c]];b=np.linalg.solve(M_.T@M_+1e-3*np.eye(M_.shape[1]),M_.T@tr.y);P[k][te.index]=np.c_[np.ones(len(te)),te[c]]@b
    P['true']=v;return P,v
def depth(f): p=f.rolling(365,min_periods=180).rank(pct=True);return pd.Series(np.select([p<=1/3,p<=2/3,p>2/3],[.08,.12,.16],np.nan),f.index)
def rows(k):
    from port import paths,exit_rule,cost
    from strict import prep
    X=[]
    for dep in(.08,.12,.16):
        r=prep(k,dep);cp,op,bp,brp=paths(r);ref=(r.ref/r.e-1).values;c=np.asarray(cost(r,k));J,px=exit_rule(cp,op,brp,ref,frac=1.);q=r[['sym','ts','nears']].copy();q['y']=px-c;q['y2']=px-2*c;q['ex']=r.ts.values+J*60000;q['dep']=dep;X.append(q)
    return pd.concat(X,ignore_index=True)
def earn(R_,D,a):
    from strict import book
    from port import ser
    d=pd.to_datetime(R_.ts,unit='ms').dt.floor('D');r=R_[(R_.dep.values==(D if np.isscalar(D) else D.reindex(d).values))].sort_values('ts',kind='stable').reset_index(drop=True);z=book(r,r.ex.values,.01,cap=.10,key='nears');return ser(r.ts[z],.01*r.y[z])[a:],ser(r.ts[z],.01*r.y2[z])[a:],int(z.sum()),100*float(r.y[z].mean())
def tst(s):
    m=s.groupby(s.index.to_period('M')).sum();y=len(s)/365.25;p=100*s.sum()/y;t=min(abs(s.mean()/s.std()*len(s)**.5),abs(m.mean()/m.std()*len(m)**.5)) if s.std()>0 else 0
    return dict(pts=round(p,2),se=round(abs(p/t),2) if t else 0.,p=round(float(st.norm.sf(np.sign(p)*t)),4))
if __name__=='__main__':
    P,v=fore();a='2020-08-01';e={k:((v-P[k])**2)[a:] for k in('past','opt')};ok=e['past'].notna()&e['opt'].notna();O_={'forecast error, squared, gain % of option over past':round(100*float(1-e['opt'][ok].mean()/e['past'][ok].mean()),1)}
    D={k:depth(P[k]) for k in P};x=(D['past']!=D['opt'])[a:];O_['days with another depth']=round(float(x.mean()),2);ks=sys.argv[1:];S={}
    for k in ks:
        R_=rows(k)
        for n,q in(('past',D['past']),('opt',D['opt']),('true movement known',D['true']),('always 8',.08),('always 12',.12),('always 16',.16)):
            s,s2,nf,av=earn(R_,q,a);S[k,n]=(s,s2);O_[f'{k} {n}']=dict(tst(s),fills=nf,net=round(av,2),double_cost=tst(s2)['pts'])
        w=S[k,'opt'][0]-S[k,'past'][0];O_[f'{k} opt less past']=dict(tst(w),days_that_differ=int((w!=0).sum()))
    pool=lambda n,i=0:sum(S[k,n][i] for k in ks)/len(ks)
    for n in('past','true movement known','always 8','always 12','always 16'): O_[f'pool opt less {n}']=dict(tst(pool('opt')-pool(n)),double=tst(pool('opt',1)-pool(n,1))['pts'])
    O_['pool true less past']=tst(pool('true movement known')-pool('past'));w=pool('opt')-pool('past');O_['by year opt less past']={str(i):round(100*x,2) for i,x in w.groupby(w.index.year).sum().items()};O_['registered']=O_['pool opt less past']
    g=np.random.default_rng(3);RR={k:rows(k) for k in ks};N_=[]
    for i in range(60):
        q=D['opt'].copy();i0=q.first_valid_index();u=q[i0:].values;q[i0:]=np.roll(u,int(g.integers(60,len(u)-60)));N_.append(tst(sum(earn(RR[k],q,a)[0] for k in ks)/len(ks)-pool('past'))['pts'])
    O_['negative control: option depth of another day, less past']=[round(float(np.mean(N_)),2),round(float(np.std(N_)),2)]
    json.dump(O_,open(O+'t2_'+''.join(ks)+'.json','w'),indent=1);print(json.dumps(O_,indent=0).replace('\n',' ').replace('},','},\n'));pool('opt').to_csv(R+'t2_opt_'+''.join(ks)+'.csv')
