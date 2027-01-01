from m1x import *
import m1
def rule2(g,W,k,c):
    m=g.rolling(W,min_periods=200).median().shift(1); s=g.rolling(W,min_periods=200).std().shift(1); en=(g<m-np.maximum(k*s,.01)); ex=g>=m; h=np.zeros(len(g)); on=0
    for i in range(len(g)):
        if on and ex.iloc[i]: on=0
        elif not on and en.iloc[i]: on=1
        h[i]=on
    return pd.Series(h,g.index)
def desk(rl,names=('PHYS','CEF','PSLV','SPPP'),k=2):
    m1.rule=rl; O={};D={};T={}
    for s in names: c=COST[s]; x=m1.switch(s,R[s],250,k,c,1); O[s]=x.gross-x.turn*c; D[s]=O[s]-x.turn*c; T[s]=x
    return pd.DataFrame(O),pd.DataFrame(D),T
old=m1.rule
for nm,rl,k,names in(('planned side reading of M1b: frozen rule, future as hedge, PHYS+CEF',old,.5,('PHYS','CEF')),('frozen rule, all four',old,.5,('PHYS','CEF','PSLV','SPPP')),('DESIGN TWO stress desk',rule2,2,('PHYS','CEF','PSLV','SPPP'))):
    O,D,T=desk(rl,names,k); m=O.fillna(0).mean(axis=1); d=D.fillna(0).mean(axis=1); print(nm)
    for a,b in((None,'2017-12-31'),('2018-01-01',None),('2022-01-01',None)): print('   ',a,b,'%+.2f (%.2f) double %+.2f'%(*st(m[a:b]),st(d[a:b])[0]))
    print('   years',(100*m.groupby(m.index.year).sum()).round(1).to_dict()); w=(1+m).cumprod(); print('    fall %.1f'%(100*(1-w/w.cummax()).max()),'without 2020 since 2018 %+.2f'%st(m['2018':][m['2018':].index.year!=2020])[0])
    if k==2:
        for s in T: x=T[s]; n=x.turn.sum()/2; print('   ',s,'trades',n,'time in %.2f'%x.h.mean(),'total %.1f%%'%(100*O[s].sum()),'deepest further gap inside a trade %.1f%%'%(100*min([(x.gross*(x.h>0)).groupby((x.h.diff()!=0).cumsum()).cumsum().min(),0])))
        m.rename('ret').to_csv('m1s_daily.csv')
