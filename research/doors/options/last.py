import sys; sys.path.insert(0,'/home/user/mint/research/doors/options'); sys.dont_write_bytecode=True
from late_m import *
D=pd.read_csv('/home/user/mint/research/doors/options/daily_M.csv',index_col=0,parse_dates=True)
B=pd.read_csv('/home/user/mint/research/bottle2/base_btc.csv',index_col=0,parse_dates=True); G=pd.read_csv('/home/user/mint/research/bottle2/base_gold.csv',index_col=0,parse_dates=True); mi=(.5*(B.e1-B.tb)+.5*(G.e1-G.tb).reindex(B.index).fillna(0))[:Z]; w=lambda x:x.groupby(pd.Grouper(freq='W')).sum(); mw=w(mi)
for c in('spy_pkg','spy_plain'): x=w(D[c]); k=w(D.spy_plain)<-.02; print(c,'weekly link with MINT 2017 on %.2f; in the %d weeks plain loses over 2%%: %.2f'%(x.corr(mw),k.sum(),x[k].corr(mw)))
print('whole record'); R=real('spy','PUT0',365,2008,2025); 
for a,b in(('2009-07','2016-12'),('2009-07','2025-06'),('2017','2019')): 
    e,_=engine(R.ex+R.o,R.ohs,R.gap); f,_=engine(R.ex,R.ohs*0,R.gap); x,y=e[a:b],f[a:b]; er=boot(x.values,y.values,126); k=x.std()/y.std(); print(a,b,'package %.2f plain %.2f gap %+.2f (%.2f)'%(SR(x),SR(y),SR(x)-SR(y),er[0]))
x,y=e['2009-07':].copy(),f['2009-07':].copy(); z=(x.index<'2020-01')|(x.index>'2020-12-31'); print('whole without 2020: %.2f against %.2f'%(SR(x[z]),SR(y[z]))); pd.DataFrame(dict(package=x,plain=y)).to_csv('/home/user/mint/research/doors/options/daily_M_whole.csv',float_format='%.6f')
