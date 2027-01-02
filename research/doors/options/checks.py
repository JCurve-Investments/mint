import sys; sys.path.insert(0,'/home/user/mint/research/doors/options'); sys.dont_write_bytecode=True
import cells as C, olib, os; from late_m import *
# 1 fair made-up market: same calendar and expiries, prices by formula at the true volatility .16, no spread: every cell must give about zero, sold at 3 points dear about +3
S,_=under('spy'); g=np.random.default_rng(1); out=[]
for k in range(4):
    f=pd.Series(100*np.exp(np.cumsum(g.standard_normal(len(S))*.16/252**.5-.16**2/504)),S.index)
    P=pd.read_pickle('/tmp/optfull/p_spy.pkl').reset_index(); P=P[(P.date>='2012')&(P.date<'2014')]; ses=S.index; i0=ses.get_indexer(P.date); i1=np.searchsorted(ses.values,P.expiration.values,side='right')-1; P['T']=(i1-i0)/252; P=P[P['T']>0]; P['n']=(P.expiration-P.date).dt.days; P['F']=P.S=f.reindex(P.date).values; P['atm']=.16; P['df']=1.
    os.makedirs('/tmp/optfake',exist_ok=True); rows=[]
    for z in np.arange(-2.2,2.21,.1):
        for c in(True,False): q=P[['date','expiration']].copy(); K=P.F*np.exp(z*.16*P['T']**.5); q['strike']=K; q['call']=c; p=bs(P.F.values,K.values,np.full(len(P),.16),P['T'].values,c); q['bid']=p-1e-6; q['ask']=p+1e-6; rows.append(q)
    pd.concat(rows).to_parquet('/tmp/optfake/spy.2012.ok'); P.set_index(['date','expiration']).to_pickle('/tmp/optfake/p_spy.pkl')
    src=open('/home/user/mint/research/doors/options/cells.py').read().replace('/tmp/optfull/','/tmp/optfake/').split("if __name__")[0]; ns={'__name__':'x'}; exec(src,ns); ns['under']=lambda m:(f,f.pct_change())
    O=ns['run']('spy',2012,2013); out.append(O.groupby(['L','cell']).mid_long.mean().unstack(0))
A=sum(out)/4; print('fair market, long at middle price, points of volatility (4 paths; want about 0):\n',A.round(2).to_string())
# 2 parity: yearly calls + bills against shares + yearly puts at real quotes
for m in('spy','iwm'):
    a=real(m,'x',365,2016,2025,legs=[(0.,1,1)]); b=real(m,'PUT0',365,2016,2025); x=a.o['2017':]; y=(b.ex+b.o)['2017':]; print(m,'calls + bills: %.2f points a year, swing %.1f; shares + puts %.2f, %.1f; daily link %.3f'%(25200*x.mean(),100*x.std()*252**.5,25200*y.mean(),100*y.std()*252**.5,x.corr(y)))
# 3 neighbours, 2017 on, description only
for f,L in(('PUT0',91),('PUT0',30),('PUT1',365),('PS',365),('COLH',365),('COL1',30)): print(f,L); compare(f,L,2016,2025,'2017-01-03',markets=('spy',))
# 4 by year gap of SPY package
D=pd.read_csv('/home/user/mint/research/doors/options/daily_M.csv',index_col=0,parse_dates=True); k=D.spy_pkg.std()/D.spy_plain.std(); print('package less plain at equal swing, points by year',(100*(D.spy_pkg-k*D.spy_plain)).groupby(D.index.year).sum().round(1).to_dict())
B=pd.read_csv('/home/user/mint/research/bottle2/base_btc.csv',index_col=0,parse_dates=True); G=pd.read_csv('/home/user/mint/research/bottle2/base_gold.csv',index_col=0,parse_dates=True); mi=(.5*B.e1+.5*G.e1.reindex(B.index).fillna(0))[:Z]; w=lambda x:x.groupby(pd.Grouper(freq='W')).sum(); mw=w(mi); print('weekly link with MINT 2017 on: package %.2f plain %.2f'%tuple(w(D[c]).corr(mw) for c in('spy_pkg','spy_plain')),'| weeks when shares fall 3%+: %.2f %.2f'%tuple(w(D[c])[w(D.spy_plain)<-.02].corr(mw) for c in('spy_pkg','spy_plain')))
