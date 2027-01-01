import pandas as pd,numpy as np
X=pd.concat([pd.read_pickle(f'/tmp/rev_{t}.pkl') for t in('spy','qqq','iwm')]); X['d']=pd.to_datetime(X.d)
days=pd.DatetimeIndex(sorted(X.d.unique())); U=252*2/21  # points a year = mean share x 2%/21 x 252 x100
def sc(col,g,a,b,scale=1,L=63):
    Y=X[(X.d>=a)&(X.d<=b)]; z=Y[col].where(Y.gate if g=='in' else ~Y.gate if g=='out' else Y.gate|True,0.); m=z.groupby([Y.d,Y.mkt]).first().unstack().mean(axis=1); m=m[m.notna()]*scale
    n=len(m)//L; k=m.values[-n*L:].reshape(n,L).mean(1); return U*m.mean(),U*k.std(ddof=1)/n**.5,m.std()
P=(('2008-01-01','2016-12-31'),('2017-01-01','2025-06-30'))
print('days',len(X),'usable',X.groupby('mkt').size().to_dict())
for c in('A','Am','A0','Awrong','B','Bm','D0','D1','Dvb','Dvm','D0w','D1w','Dvbw','Dvmw'):
    print('%-7s'%c,*['%s %+.2f (%.2f)'%(g,*sc(c,g,*p)[:2]) for g in('in','out','all') for p in P])
sa=sc('A','in',*P[1])[2]
print('EQUAL SWING to A, gate, 2017 on (day part sd):'); 
for c in('A','Am','B','D1','D1w','Dvbw'): r=sc(c,'in',*P[1]); print(c,'sd %.3f'%r[2],'scaled %+.2f (%.2f)'%(r[0]*sa/r[2],r[1]*sa/r[2]))
print('max loss of A in variance units (index contract = 3.0 of K2/2... ie ml/(w2/2)) median',X.ml.median(),X.ml.quantile([.1,.9]).tolist())
X['gap']=(X.V-X.vb); X['gm']=X.V-X.vm; X['g_atm']=X.V-X.va; X['sh']=X.gap/X.V
Y=X[X.d>='2017']; print('index share median all %.3f since17 %.3f; q10,90'%(X.sh.median(),Y.sh.median()),X.sh.quantile([.1,.9]).round(3).tolist(),'by mkt',X.groupby('mkt').sh.median().round(3).to_dict())
print('median pts since17: gap %.2f, mid gap %.2f, V-ATM %.2f, spread %.2f'%tuple(100*Y[c].median() for c in('gap','gm','g_atm'))[:3]+() if 0 else (100*Y[['gap','gm','g_atm']].median()).round(2).to_dict(),'spread',round(100*(Y.vm-Y.vb).median(),2))
print('out-of-the-money strip vol (uncapped part only) vs V',(100*(X.V-X.strd)).median().round(2)); print('corr ATM vs V',X.groupby('mkt').apply(lambda g:g.va.corr(g.V)).round(3).to_dict(),'sd V-ATM',(100*X.g_atm).std().round(2))
print('V-rv mean 17+',100*(Y.V-Y.rv).mean().round(4),'vb-rv',100*(Y.vb-Y.rv).mean().round(4),'atm-rv',100*(Y.va-Y.rv).mean().round(4)); print('F/S-1 |med|',(X.F/X.S-1).abs().median(),'atm spread % of S by year',X.groupby(X.d.dt.year).spr.median().round(3).to_dict())
print('worst share A',X.A.min(),X.A.quantile(.01),'B',X.B.min())
print('after by yr A in',(U/252*X.A.where(X.gate,0).groupby([X.d.dt.year,X.mkt]).sum().unstack().mean(axis=1)).round(2).to_dict())
