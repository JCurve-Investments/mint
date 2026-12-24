"""C1: gold 1971-09 to 2000-08 on monthly averages, one free month between signal and fill. Controls included."""
import sys, json; sys.path.insert(0,'/home/user/mint/research/fundamental/verify')
from rebuild import *
def rule(P,bill,a=2,b=7,cost=.0005,skill=0.):
    """P monthly averages; returns excess profit of rule and of constant holding, by the month it is earned"""
    r=P.pct_change(); on=P.rolling(a).mean()>P.rolling(b).mean(); v=np.sqrt((r**2).ewm(halflife=6).mean()*18); t=np.where(on&v.notna(),np.minimum(.85,.12/v),0.); t=pd.Series(t,P.index)
    w=t.shift(2)              # known at end of m, filled at the average of m+1, earns m+1 -> m+2
    x=r-bill; f=w*x-w.diff().abs()*cost; return f,x,w
def test(P,bill,A1,Z1,B=4000,seed=7,**k):
    f,x,w=rule(P,bill,**k); f,x,w=f[A1:Z1],x[A1:Z1],w[A1:Z1]; d=(f-w.mean()*x).values; n=len(d); L=12; s=np.random.default_rng(seed).integers(0,n-L+1,(B,n//L)); C=np.r_[0,np.cumsum(d)]; m=(C[s+L]-C[s]).sum(1)/(n//L*L); g=d.mean(); p=float(((m-m.mean())>=g).mean())
    return dict(gain_points=round(1200*g,2),se=round(1200*float(m.std()),2),p=round(p,4),lo=round(1200*(g-np.quantile(m-m.mean(),.95)),2),hi=round(1200*(g-np.quantile(m-m.mean(),.05)),2),avg_weight=round(float(w.mean()),2),excess_pts=round(1200*float(f.mean()),2),sharpe_ex=round(float(f.mean()/f.std()*12**.5),2),hold_sharpe=round(float(x.mean()/x.std()*12**.5),2),months=n)
def data():
    g=pd.read_csv(O+'gold_monthly.csv'); g=g[g.iloc[:,0]<'2025-07']; P=pd.Series(g.iloc[:,1].astype(float).values,pd.PeriodIndex(g.iloc[:,0],freq='M'))['1968-04':]; b=tb(); b=b.groupby(b.index.to_period('M')).mean().shift(1).reindex(P.index)/12; return P,b
if __name__=='__main__':
    P,b=data(); R={}
    # controls first
    g=np.random.default_rng(5); r=P['1971-01':'2000-08'].pct_change().dropna(); idx=r.index; sd=r.std()*1.5**.5/30**.5; out={}
    for nm,PL in (('no memory',0),('planted, drift 1.65% a month switching yearly',.0165),('planted, drift 3%',.03),('planted, drift 4%',.04),('planted, drift 5%',.05)):
        ps=[];gs=[]
        for i in range(500):
            e=g.normal(r.mean()/30,sd,(len(idx),30)); 
            if nm!='no memory':   # drift switches with a slow hidden state (mean spell 12 months); size set so a perfect follower gains well above 4; measured gain reported
                st=np.where(np.cumsum(g.random(len(idx))<1/12)%2==0,1,-1); e=e+(st*PL/30)[:,None]
            lp=np.cumsum(e.ravel()).reshape(e.shape); Q=pd.Series(100*np.exp(lp).mean(1),idx); t=test(Q,b.reindex(idx),'1971-09','2000-08',B=400); ps.append(t['p']); gs.append(t['gain_points'])
        out[nm]=dict(pass_rate=round(float((np.array(ps)<.05).mean()),3),mean_gain=round(float(np.mean(gs)),2)); print(nm,out[nm])
    R['controls']=out
    R['C1']=test(P,b,'1971-09','2000-08'); print('C1',R['C1'])
    R['C1 costs x2']=test(P,b,'1971-09','2000-08',cost=.001); R['C1 gold cost .35%']=test(P,b,'1971-09','2000-08',cost=.0035)
    for a,c in ((2,5),(2,10),(3,7)): R[f'neighbour {a}/{c}']=test(P,b,'1971-09','2000-08',a=a,b=c)
    for a,z in (('1971-09','1980-12'),('1981-01','1990-12'),('1991-01','2000-08')): R[f'part {a}']=test(P,b,a,z)
    R['same stand-in 2001-2025']=test(P,b,'2001-10','2025-06'); 
    G=gold(gross=True,rawcap=True,simple=True,adjust=False,fee=.0005,slip=0,idle=False); T=tb().shift(1).reindex(G.index)/365; f=(G.price+G.cost-G.w.shift(1)*T); x=(rd('y_GCF').close.dropna().pct_change().reindex(G.index).fillna(0)-T); w=G.w.shift(1); s=slice('2001-10','2025-06'); R['daily rule 2001-2025']=dict(gain_points=round(36500*float((f-w[s].mean()*x)[s].mean()),2),sharpe_ex=round(float(f[s].mean()/f[s].std()*365**.5),2),hold_sharpe=round(float(x[s].mean()/x[s].std()*365**.5),2)); fm=rule(P,b)[0]; m=f.groupby(f.index.to_period('M')).sum(); R['daily rule 2001-2025']['monthly_corr_with_stand_in']=round(float(m['2001-10':].corr(fm)),2)
    for k,v in R.items(): print(k,v)
    json.dump(R,open('/home/user/mint/research/fundamental/verify/r4_c1.json','w'),indent=1,default=float)
