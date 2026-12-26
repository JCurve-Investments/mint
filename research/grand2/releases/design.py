"""Design period only (to December 2022). Writes out/design.json. Nothing after 2022 is used."""
import sys; sys.path.insert(0,'/home/user/w/r/research/grand2/releases')
from lib import *; import events,json,warnings; warnings.filterwarnings('ignore')
rng=np.random.default_rng(1); e=events.build(); M=events.moments(e); O={}
yy=e[e.name=='cpi_yy'][['t','a']].sort_values('t'); 
def regime(t): return np.array([yy.a.values[(yy.t<x).values][-1] for x in t])>3
def fam(name,M=M):
    if name=='CPI+NFP': m=M[M.fam.isin(['CPI','NFP'])]
    elif name=='all': m=M
    else: m=M[M.fam==name]
    return m.sort_values('t').reset_index(drop=True)
def rows(c,name,M=M):
    A=arr(c); m=fam(name,M); m['i']=ix(m.t); m['r60']=ret(A,m.i,-1,60); m['hot']=regime(m.t)
    m['B']=0.
    for f,g in m.groupby('fam'): m.loc[g.index,'B']=rule_B(g.s.values,g.r60.values,g.t)
    m=m[np.isfinite(m.r60)]
    if name=='all':   # one trade per clock time: largest surprise
        m=m.assign(z=m.s.abs()).sort_values(['t','z']).drop_duplicates('t',keep='last')
    return A,m.reset_index(drop=True)
def sgn(m,rule): return {'A':-np.sign(m.s),'B':m.B*np.sign(m.s),'C':-np.sign(m.s)*m.hot}[rule]
if __name__=='__main__':
    for c in ('BTC','PAXG'):
        A=arr(c); res=[]
        # clock check: minute volume at the release minute against the hour before
        for f in ('CPI','NFP','claims','other'):
            m=fam(f); m=m[(m.t<SPLIT)&(m.t>=('2020-09-01' if c=='PAXG' else '2017-08-18'))]; i=ix(m.t); v=np.array([A[4][i+k].mean()/max(1,np.mean([A[4][i-60+q].mean() for q in range(55)])) for k in (-2,-1,0,1,2)])
            O[f'{c}_vol_{f}']=v.round(2).tolist()
        # speed
        for f in ('CPI','NFP','claims','other'):
            _,m=rows(c,f); m=m[m.t<SPLIT]
            for lab,q in (('all',m),('to2019',m[m.t<'2020']),('2020-22',m[m.t>='2020']),('cpi>3',m[m.hot]),('cpi<=3',m[~m.hot])):
                O[f'{c}_speed_{f}_{lab}']={str(h):[round(float(x),2) for x in slope(q.s,ret(A,q.i,-1,h),q.t)] for h in (0,1,2,5,15,30,60,240,1440)} if len(q)>8 else None
        # grid
        for f in ('CPI','NFP','CPI+NFP','claims','all'):
            _,m=rows(c,f); m=m[m.t<SPLIT]
            for d in (1,5):
                for h in (30,240,1440):
                    r=ret(A,m.i,d,d+h); co=fee(c)+slip(A,m.i,d,c)
                    for th in (0,.5):
                        for ru in 'ABC':
                            p=sgn(m,ru).values*(m.s.abs()>th).values; k=(p!=0)&np.isfinite(r); 
                            if k.sum()<25: continue
                            g=cl((p*r)[k],m.t[k]); n=cl((p*r-co)[k],m.t[k]); res.append((f,d,h,th,ru,int(k.sum()),g[0],n[0],n[1],n[0]/n[1],g[0]/g[1]))
        R=pd.DataFrame(res,columns='fam d h th rule n gross net se t tg'.split()).sort_values('t',ascending=False); R.to_csv(f'/home/user/w/run/r2/releases/grid_{c}.csv',index=False)
        # shuffled surprises: distribution of the best net and gross t
        best=[]
        for b in range(200):
            mm=M.copy()
            for ff,g in mm.groupby('fam'): mm.loc[g.index,'s']=rng.permutation(g.s.values)
            bt=[]
            for f in ('CPI','NFP','CPI+NFP','claims','all'):
                _,m=rows(c,f,mm) if b<0 else (A,None)
                break
            break
        O[c+'_top']=R.head(6).round(2).values.tolist(); O[c+'_medgross']=float(R.gross.median()); print(c); print(R.head(12).round(2).to_string()); print('best gross'); print(R.sort_values('tg',ascending=False).head(6).round(2).to_string()); print('n configs',len(R),'net>0',(R.net>0).mean())
        # price only
        res=[]
        for f in ('CPI+NFP','all'):
            _,m=rows(c,f); m=m[m.t<SPLIT]; f1=ret(A,m.i,0,1)
            for d in (1,2):
                for h in (30,240,1440):
                    r=ret(A,m.i,d,d+h); co=fee(c)+slip(A,m.i,d,c)
                    for th in (0,20):
                        for w in (1,-1):
                            p=w*np.sign(f1)*(np.abs(f1)>th); k=p!=0; 
                            if k.sum()<25: continue
                            g=cl((p*r)[k],m.t[k]); n=cl((p*r-co)[k],m.t[k]); res.append((f,d,h,th,w,int(k.sum()),g[0],n[0],n[1],n[0]/n[1],g[0]/g[1]))
        Q=pd.DataFrame(res,columns='fam d h th dir n gross net se t tg'.split()).sort_values('t',ascending=False); O[c+'_priceonly']=Q.head(6).round(2).values.tolist(); print('price only'); print(Q.head(8).round(2).to_string())
    json.dump(O,open('/home/user/w/r/research/grand2/releases/out/design.json','w'),indent=0)
    for k,v in O.items():
        if '_speed_' in k and v: print(k,'n',v['60'][2],' '.join(f"{h}:{x[0]:.0f}({x[1]:.0f})" for h,x in v.items()))
        if '_vol_' in k: print(k,v)
