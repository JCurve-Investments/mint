"""Checks, T1 and T2"""
from core import *
p=panel(); ix=p.index; st=state(p.yb,p.rf); w=st.shift(1).fillna(0); w.iloc[-1]=0
fee=lambda f: f*p.days/365
mB=-p.fr+p.tb-fee(.0095); mS=-2*p.fr+p.tb-fee(.0095); mC=p.S.pct_change().fillna(0)-fee(.0025)
def real(s,m,c='adj'):
    v=yh(s,c).reindex(ix); r=v/v.shift(1)-1; return r.where(r.notna(),np.nan)
rB,rS,rC=real('BITI',0),real('SBIT',0),real('IBIT',0,'close')
for n,r,m in(('BITI',rB,mB),('SBIT',rS,mS),('IBIT',rC,mC)):
    j=r.notna(); d=(r-m)[j]; y=(ix[j][-1]-ix[j][0]).days/365.25; print(n,'real less model, points a year %.2f (%.2f) link %.4f'%(100*d.sum()/y,100*d.std()*len(d)**.5/y,np.corrcoef(r[j],m[j])[0,1]),years(d))
def mix(r,m):  # gaps of two sessions (holidays of one market) use the model, rest real
    return r.where(r.notna(),m)
B,S,C=mix(rB,mB),mix(rS,mS),mix(rC,mC)
if __name__=='__main__':
    print('on share',years(w/252*1)); print('basis less bills when on by year',{int(a):round(100*float(((p.yb-p.rf)[g.index][w[g.index]>0]).mean()),1) for a,g in p.groupby(ix.year)})
    def show(t,r):
        print(f'{t:44s}',*(f'{a}: %.2f (%.2f) fall %.2f'%stat(r.main,a) for a in('2018','2022','2023')),'| drift in 2022: %.2f (%.2f) fall %.2f'%stat(r.drift,'2022'),years(r.main))
    R1=pair(ix,w,C,B,p.tb,1); R2=pair(ix,w,C,S,p.tb,2); 
    for t,l,s in(('T1 sleeve BITI',1,B),('T2 sleeve SBIT',2,S)):
        for k in(1,2): show(f'{t} cost x{k}',pair(ix,w,C,s,p.tb,l,k=k))
        for bd in(.02,.1): show(f'{t} band {bd}',pair(ix,w,C,s,p.tb,l,band=bd))
        ws=state(p.yb,p.rf,.04,.01).shift(1).fillna(0); show(t+' second rule',pair(ix,ws,C,s,p.tb,l)); show(t+' one more day late',pair(ix,w.shift(1).fillna(0),C,s,p.tb,l)); show(t+' model only',pair(ix,w,mC,mB if l==1 else mS,p.tb,l))
    jj=rS.notna()&rC.notna(); i2=ix[ix>='2024-04-04']; 
    for t,l,s in(('BITI, real only Apr 2024 on',1,B),('SBIT, real only Apr 2024 on',2,S)): print(t,stat(pair(i2,w[i2],C[i2],s[i2],p.tb[i2],l).main),stat(pair(i2,w[i2],C[i2],s[i2],p.tb[i2],l).drift))
    # idle money of MINT
    b=pd.read_csv('/home/user/mint/research/bottle2/base_btc.csv',index_col=0,parse_dates=True).held; g=pd.read_csv('/home/user/mint/research/bottle2/base_gold.csv',index_col=0,parse_dates=True).held; hb=b.reindex(ix).ffill(); hg=g.reindex(pd.date_range(g.index[0],END)).ffill().reindex(ix)
    out={}
    for m in(1.,.6,.38):
        idle=(1-m*.5*(hb+hg)-.05).clip(lower=0).shift(1).fillna(0)
        print('MINT size',m,'idle on average since 2022 %.2f, on pair days %.2f'%(idle['2022':].mean(),idle['2022':][w['2022':]>0].mean()))
        for t,R in(('BITI',R1),('SBIT',R2)):
            ch=5e-4*idle.diff().abs().fillna(0)*(w.shift(1).fillna(0)); a=R.main*idle-ch; out[(t,m)]=a; a2=a-R.cost*idle-ch; print('  ',t,'account',*(f'{z}: %.2f (%.2f) fall %.2f'%stat(a,z) for z in('2018','2022','2023')),'x2 cost %.2f (%.2f)'%stat(a2,'2022')[:2],years(a))
    a=.4*R1.main; out[('T1',.4)]=a; print('T1 account 40%',*(stat(a,z) for z in('2018','2022','2023')))
    pd.DataFrame({f'{k[0]}_{k[1]}':v for k,v in out.items()}).round(8).to_csv('daily_pair.csv')
    from math import erf
    base=pd.read_csv('/home/user/mint/research/bottle2/base_btc.csv',index_col=0,parse_dates=True).e1; gb=pd.read_csv('/home/user/mint/research/bottle2/base_gold.csv',index_col=0,parse_dates=True).e1; M=(base/2+gb.reindex(base.index).fillna(0)/2); mm=(M.groupby(M.index.to_period('M')).sum()); q=out[('SBIT',1.)]; q=q.groupby(q.index.to_period('M')).sum(); z=pd.concat([mm,q],axis=1).dropna()['2022':]; print('link by month with MINT %.2f'%z.corr().iloc[0,1],'worst ten MINT months since 2018, pair sum %.2f'%(100*pd.concat([mm,q],axis=1).dropna().nsmallest(10,0).iloc[:,1].sum()) if 0 in z.columns else z.columns)
