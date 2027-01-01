"""Second design in the joint histories: engine = half F1 + half G (US, held only while the yield gap is 1 point or more)."""
from joint import *; from data import fred
def Gdaily():
    y=pd.concat([fred('LTGOVTBD')[:'1953-03'],fred('GS10')])/100; s=pd.concat([fred('M1329AUSM193NNBR')[:'1933-12'],fred('TB3MS')])/100; s=s.reindex(y.index).ffill(limit=3)
    from data import bondret
    r=bondret(y,10,1/12)-s.shift(1)/12; w=(.10/(r.ewm(halflife=12,min_periods=6).std()*12**.5*1.22)).clip(upper=1).shift(2); h=(w*((y-s)>=.01).astype(float).shift(2)); h.index=h.index.to_period('M')
    H=pd.Series(h.reindex(t.index.to_period('M')).values,t.index).fillna(0); return H*(t.b-t.tb)-H*.001*t.gap/365-H.diff().abs().fillna(0)*.0005,H
g,H=Gdaily()
def main():
    S=share(); q=cal(g,'r'); sg=pd.Series(q,pd.date_range('1928-04-01','2025-06-30')).resample('ME').sum().std()*12**.5; q=q-q.mean(); z=np.random.default_rng(21).standard_normal(N); O=[]
    m1=g.groupby(g.index.to_period('M')).sum(); f1=engines(t).F1; m2=f1.groupby(f1.index.to_period('M')).sum(); print('G swing %.3f, link with F1 %.2f (1928-84 %.2f, 1985 on %.2f)'%(sg,m1.corr(m2),m1[:'1984'].corr(m2[:'1984']),m1['1985':].corr(m2['1985':])))
    ev=np.argwhere(np.random.default_rng(77).random((N,D),dtype=np.float32)<1/3650)
    for both,Sm in((.10,.657),(.14,.85)):
        M=MINT(both)
        for RF,RG in((.26,.3),(.26,.2),(.2,.2),(.3,.5)):
            E,F=join(M,S,RF); F=.5*F+.5*(q.astype(np.float32)[S['i']]+((RG+.15*z)*sg/365).astype(np.float32)[:,None]); sw=.5*np.sqrt(S['sw']**2+sg**2); R=.5*(RF*S['sw']+RG*sg)/sw; ratio=size(Sm,R,.2,ss=sw)
            for X in((None,1,2,4) if (RF,RG)==(.26,.3) else (None,)):
                E1,F1=E,F
                if X: E1=E.copy();E1[ev[:,0],ev[:,1]]-=.10; F1=F.copy();F1[ev[:,0],ev[:,1]]-=.5*.10*X
                tg=med(T/365+.52*E1); b=meas(T/365+.52*E1)
                for lab,k in(('formula',None),('grid',.2),('grid',.3),('grid',.4),('grid',.6)):
                    if X and k: continue
                    s=ratio*.5 if k is None else k
                    for _ in range(3 if k is None else 1):
                        m=solve(E1,F1,s,tg)
                        if k is None: s=ratio*m
                    x=meas(T/365+m*E1+s*F1); d=dict(plan=both,RF=RF,RG=RG,R=round(R,2),X=X,size=lab,mint=round(m,3),engine=round(s,3),base='%.1f/%.1f/%.1f'%(b['fall'],b['fall20'],b['lose']),fall_chg=round(float(100*(x['fall']/b['fall']-1)),1),fall20_chg=round(float(100*(x['fall20']/b['fall20']-1)),1),lose_chg=round(float(x['lose']-b['lose']),2)); O.append(d); print(d,flush=True)
    pd.DataFrame(O).to_csv(HERE+'out_joint2.csv',index=False)
if __name__=='__main__': main()
