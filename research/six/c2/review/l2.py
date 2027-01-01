from my import *
R=pd.read_pickle('/tmp/rev_l.pkl')
def reg(R,a,b,lag=1,drop=(),dem=True):
    T=[]
    for m,x in R.groupby('m'):
        if m in drop: continue
        x=x.drop(columns='m').asfreq('Q') if False else x.drop(columns='m'); y=pd.DataFrame(dict(x=x.F.shift(lag),y=x.S))[a:b].dropna()
        if len(y)<6: continue
        if dem: y=y-y.mean()
        T.append(y.assign(m=m))
    T=pd.concat(T); b_=(T.x*T.y).sum()/(T.x**2).sum(); u=T.y-b_*T.x; k=(T.x*u).groupby(T.index).sum(); return round(b_,3),round((k**2).sum()**.5/(T.x**2).sum(),3),T.m.nunique(),len(T)
for dr in((),('eurchf','eurgbp')):
    print(dr,'dev',reg(R,'2009','2016',drop=dr),'exam',reg(R,'2017','2025Q1',drop=dr),'exam to 24Q4',reg(R,'2017','2024Q4',drop=dr),'all',reg(R,'2009','2025Q1',drop=dr),'raw dev/exam',reg(R,'2009','2016',drop=dr,dem=False),reg(R,'2017','2025',drop=dr,dem=False),'same q',reg(R,'2009','2016',0,dr),reg(R,'2017','2025',0,dr))
