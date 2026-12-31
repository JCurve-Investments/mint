import sys; sys.path[:0]=['/home/user/mint/research/six/years']
import os; os.chdir('/home/user/mint/research/six/years')
from sim import *
from scipy.stats import norm
from scipy.optimize import minimize
OUT='/home/user/mint/research/six/third/'
yh=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','c','adj','kind']); yh['d']=pd.to_datetime(yh.date).values.astype('datetime64[ns]'); yh=yh[yh.d<='2025-06-30']
def ser(m,col='c'): return yh[yh.m==m].set_index('d')[col].sort_index().pipe(lambda s:s[~s.index.duplicated()])
def eng(c,tr,trend=True,sw=.10,cost=.0005):
    """c price, tr total return daily; size known at the close, held next day"""
    v=(tr.ewm(halflife=20).std()*252**.5); w=(sw/v).clip(upper=1.); w[:60]=0
    if trend: w=w*np.where(c>c.rolling(200).mean(),1.,.5); w[:200]=0
    # trade when off by a fifth
    a=w.values; h=np.zeros(len(a)); cur=0.
    for i in range(len(a)):
        if abs(a[i]-cur)>.2*max(a[i],1e-9): cur=a[i]
        h[i]=cur
    h=pd.Series(h,c.index); ex=h.shift(1).fillna(0)*tr-h.diff().abs().fillna(0)*cost; return ex,h.shift(1).fillna(0)
tbl=pd.read_csv('/tmp/ext/dtb3.csv'); tb3=pd.to_numeric(tbl.iloc[:,1],errors='coerce'); tb3.index=pd.to_datetime(tbl.iloc[:,0]); tb3=(tb3/100).ffill()
irx=ser('^IRX')/100
def rf(i): 
    r=tb3.reindex(i,method='ffill'); q=irx.reindex(i,method='ffill'); return r.fillna(q).fillna(.03)/252
def sh(x): x=x.dropna(); return x.mean()/x.std()*252**.5
print('T-bill file from',tb3.index[0].date())
rows=[]
for m in ['^GSPC','^FTSE','^GDAXI','^N225','^HSI','^AXJO','^FCHI','^AEX','^SSMI','^IBEX','^BVSP','^MXX','^KS11','^TWII','^BSESN','^JKSE','^KLSE','^STI','^GSPTSE']:
    c=ser(m); c=c[:'2014-12-31']; dv=0 if m in('^GDAXI','^BVSP') else (.035 if m=='^GSPC' else .025)
    r=c.pct_change()+dv/252; loc={'^BVSP':.0,'^MXX':0,'^JKSE':0,'^BSESN':.0}.get(m); 
    if loc is not None: continue     # high local interest rates, T-bill comparison not honest
    e,h=eng(c,r.fillna(0)); f=rf(c.index); x=(e-h*f)[250:]; s=(r-f)[250:]; rows.append((m,str(c.index[0])[:10],round(sh(s),2),round(sh(x),2),len(x)/252))
t=pd.DataFrame(rows,columns=['m','from','steady','E3a','yrs']); print(t.round(2).to_string()); print('mean steady, E3a:',t.steady.mean().round(2),t.E3a.mean().round(2),' US alone',t.E3a[0])
spy,sa=ser('SPY'),ser('SPY','adj'); tlt,ta=ser('TLT'),ser('TLT','adj')
e,h=eng(spy,sa.pct_change().fillna(0)); f=rf(spy.index); E3a=e-h*f; e2,h2=eng(tlt,ta.pct_change().fillna(0),trend=False); E3t=e2-h2*rf(tlt.index)
X=load(); X['e3a']=E3a.reindex(X.index).fillna(0); X['e3t']=E3t.reindex(X.index).fillna(0); X['h3a']=h.reindex(X.index).ffill(); 
print('E3a 2015-19',round(sh(E3a['2015-10':'2019']),2),' 2020-25',round(sh(E3a['2020':]),2),'bonds',round(sh(E3t['2015-10':'2019']),2),round(sh(E3t['2020':]),2))
REW=float(sys.argv[1]) if len(sys.argv)>1 else min(.3,max(0,t.E3a.mean()),max(0,t.E3a[0])); GOLD=float(sys.argv[2]) if len(sys.argv)>2 else .06; print('reward used',round(REW,2),'gold plan',GOLD)
import lib
c0=calib(X,gold=.06); c1=dict(c0) 
if GOLD!=.06: c1['mg']=c0['mg']-(np.log1p(.06)-np.log1p(GOLD))
D=pd.DataFrame(dict(btc=X.g_btc,gold=X.g_gold,e3a=X.e3a,e3t=X.e3t))[:'2019-12-31'].resample('W-FRI').sum(); S=D.std().values*52**.5; gg=pd.read_csv(H+'bottle2/base_gold.csv',index_col=0,parse_dates=True)['2006':'2019']; S[1]=(gg.e1-gg.tb).std()*252**.5; S[2]=E3a['2006':'2019'].std()*252**.5; S[3]=E3t['2006':'2019'].std()*252**.5; Co=np.maximum(D.corr().values,.1); np.fill_diagonal(Co,1); V=np.outer(S,S)*Co; T=.04; print('swings',S.round(3),'links',D.corr().round(2).values.tolist())
ig,ib=X.idle_gold.mean(),X.idle_btc.mean()
def formula(sg_b,sizes,bonds):
    a,b,s,u=sizes; w=np.array(sizes); mu=T+a*(c1['mb']-(1-ib)*T)+b*(c1['mg']-(1-ig)*T)+s*REW*S[2]+u*.1*S[3]; v=w@V@w; d=(a*c1['eb'])**2+(b*c1['eg'])**2+(s*.3*S[2])**2+(u*.3*S[3])**2; return np.expm1(mu-v/2),norm.cdf(-(mu-v/2)/np.sqrt(v+d)),v**.5
def pick(R,three=True,bonds=False,fused=False):
    B=None
    for s0 in([.2,.35,.3,.1],[.1,.5,.2,.1],[.3,.2,.1,.1]):
        bd=[(0,1),(0,1),(0,1.) if three else (0,0),(0,1.) if bonds else (0,0)]; con=[dict(type='eq',fun=lambda w:100*(formula(0,w,0)[0]-R)),dict(type='ineq',fun=lambda w:.95-(w[0]*(1-ib)+w[1]*(1-ig)+w[2]*.72+w[3]*.7))]
        if fused: con.append(dict(type='eq',fun=lambda w:w[0]-w[1]))
        o=minimize(lambda w:100*formula(0,w,0)[1],[x if q[1] else 0 for x,q in zip(s0,bd)],bounds=bd,constraints=con,method='SLSQP',options=dict(maxiter=500))
        if o.success and (B is None or o.fun<B[0]-1e-6): B=(o.fun,np.round(o.x,2))
    return B
W=World(X,N=20000); W.c=c1; rz=np.random.default_rng(77); z3,zt=rz.standard_normal(20000),rz.standard_normal(20000)
def run(w,full=False):
    a,b,s,u=w; r=W.run(wb=a,wg=b,full=full)
    for k,q,z,rw,Sx in(('e3a',s,z3,REW,S[2]),('e3t',u,zt,.1,S[3])):
        if q: x=X[k].values; r+=(q*(x-x@W.wt))[W.idx].astype(np.float32)+(q*Sx*(rw+.3*z)/365).astype(np.float32)[:,None]
    return r
R=[]; P={}
for R0 in(.08,.10,.12):
    P[R0]=dict(fused=pick(R0,False,False,True),split=pick(R0,False),third=pick(R0,True),third_bonds=pick(R0,True,True))
    for n,b in P[R0].items():
        if b is None: continue
        for full in((False,True) if R0==.10 else (False,)): R.append(dict(plan=R0,form=n+(' +disasters' if full else ''),w='/'.join(f'{x:.2f}' for x in b[1]),formula=round(b[0],1),**{k:v for k,v in show(stats(run(b[1],full))).items() if k in('ret','lose','any10','avgloss','bad20','fall','fall20','wait')}))
D=pd.DataFrame(R).round(1); print(D.to_string()); D.to_csv(OUT+f'sim_{REW:.2f}_{GOLD}.csv',index=False)
def acc(w,X): return w[0]*(X.g_btc+X.idle_btc*X.tb)+w[1]*(X.g_gold+X.idle_gold*X.tb)+(1-w[0]-w[1])*X.tb+w[2]*X.e3a+w[3]*X.e3t
from real_test import gain
def mm(x): c=(1+x).cumprod(); return 100*(c.iloc[-1]**(365/len(x))-1),100*(1-c/np.maximum(c.cummax(),1)).max()
for lab,(p,q) in {'2015-19':('2015-10-01','2019-12-31'),'2020-Jun 2025':('2020-01-01','2025-06-30')}.items():
    Y=X[p:q]; A0={n:acc(b[1],Y) for n,b in P[.10].items() if b}; print(lab,{n:tuple(np.round(mm(a),1)) for n,a in A0.items()}); 
    for n in('split','third','third_bonds'): print('  ',n,'less fused at equal swing',tuple(np.round(gain(A0[n],A0['fused'],Y.tb,1500),2)),' less split' if n!='split' else '',tuple(np.round(gain(A0[n],A0['split'],Y.tb,1500),2)) if n!='split' else '')
    print(pd.DataFrame({n:(1+a).groupby(a.index.year).prod()*100-100 for n,a in A0.items()}).round(1).to_string())
Y=X['2020-02-19':'2020-03-31']; print('Feb 19 to Mar 31 2020',{n:round(100*((1+acc(b[1],Y)).prod()-1),1) for n,b in P[.10].items() if b})
