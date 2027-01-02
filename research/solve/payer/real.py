"""D3 sizes on known years, and the ideal partner at low rewards (14% plan)"""
from d3 import *
from sim import blocks
P=pd.read_csv(HERE+'daily_parts.csv',index_col=0,parse_dates=True); X=J.load(); tb=X.tb.values; f=lambda q:tb+q[0]*P.btc.values+q[1]*P.gold.values+q[2]*P.disaster.values+q[3]*P.bond_rule.values
def st(x): w=np.cumprod(1+x); s=pd.Series(x,P.index); y=(1+s['2016':'2024']).groupby(s['2016':'2024'].index.year).prod()-1; r12=(1+s).resample('ME').prod().rolling(12).apply(np.prod,raw=True)-1; return 100*(w[-1]**(365/len(x))-1),100*(1-w/np.maximum.accumulate(w)).max(),100*(r12.dropna()<0).mean(),y
out=pd.DataFrame({'tbill':tb},P.index)
for n,q in {'D3, 10% plan':(.147,.495,.2,.157),'D3, 14% plan':(.217,.325,.172,.272),'disaster + split, 10% plan':(.162,.512,.2,0),'split alone, 10% plan':(.182,.579,0,0)}.items():
    x=f(q); lo,hi=0,2
    for _ in range(40): m=(lo+hi)/2; lo,hi=(m,hi) if st(f((m/2,m/2,0,0)))[0]<st(x)[0] else (lo,m)
    y=f((lo/2,lo/2,0,0)); a,b=st(x),st(y); J_=blocks(np.random.default_rng(7),2000,len(x),len(x),91); sr=lambda e:e.mean(-1)/e.std(-1)*365**.5; sw=(y-tb).std()*365**.5; g=(sr(x-tb)-sr(y-tb))*sw*100; ge=((sr((x-tb)[J_])-sr((y-tb)[J_]))*sw*100).std(); M=pd.Series(x-tb,P.index).resample('ME').sum(); w10=P.MINT.resample('ME').sum().nsmallest(10).index; add=pd.Series(q[2]*P.disaster+q[3]*P.bond_rule).resample('ME').sum()
    print(f'{n}: return {a[0]:.1f} fall {a[1]:.1f} 12-month windows below zero {a[2]:.0f}% | MINT alone same return size {lo:.2f}: fall {b[1]:.1f}, windows {b[2]:.0f}% | at equal swing {g:+.2f} ({ge:.2f}) points | new payers in the ten months {100*add[w10].sum():+.2f}, half swing {50*add.std()*12**.5:.2f} | 2017 {100*a[3][2017]:.1f}/{100*b[3][2017]:.1f} 2018 {100*a[3][2018]:.1f}/{100*b[3][2018]:.1f} 2022 {100*a[3][2022]:.1f}/{100*b[3][2022]:.1f}'); out[n]=x
out.round(7).to_csv(HERE+'daily_designs.csv')
W=World(.14); G=np.random.default_rng(3).standard_normal((N,D),dtype=np.float32)*(.1/365**.5)
for R in(.15,.2,.25):
    F=G+((R+.15*z[0])*.1/365).astype(np.float32)[:,None]; s=size(W.Sm,R,0.,ss=.1)*.52; print('ideal partner',R,'size %.2f'%s,[(r['by'],r['fall'],r['lose']) for r in W.cmp(s*F,'i')])
