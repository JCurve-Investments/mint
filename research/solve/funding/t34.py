"""T3 Canada and Hong Kong, T4 ether"""
from t1 import *
def cad():
    r=pd.read_csv('/tmp/core/income/fred_IR3TIB01CAM156N.csv'); r.columns=['d','v']; return pd.Series(pd.to_numeric(r.v,errors='coerce').values/100,pd.to_datetime(r.d)).ffill()
def place(a,b,ix2,rate,tz=None,lev=1,sig=w,k=1.,a_col='close',b_col='adj',lagday=0):
    A,Z=yh(a,a_col),yh(b,b_col); i=A.index.intersection(Z.index).intersection(ix2); A,Z=A[i],Z[i]; d=np.r_[0,np.diff(i.values).astype('timedelta64[D]').astype(int)]; tb=pd.Series(rate.reindex(i,method='ffill').shift(1).fillna(0).values*d/365,i); s=sig.reindex(i,method='ffill')
    if lagday: s=s.shift(lagday).fillna(0)
    return i,A/A.shift(1)-1,Z/Z.shift(1)-1,tb,s,d
for nm,a,b,z0,rt,ld in(('Canada hedged','BTCC.TO','BITI.TO','2021-04-15',cad(),0),('Canada unhedged coin','BTCC-B.TO','BITI.TO','2021-04-15',cad(),0),('Hong Kong','3042.HK','7376.HK','2024-07-22',p.rf,1)):
    i,ra,rb,tb,s,d=place(a,b,pd.date_range(z0,END),rt,lagday=ld); ra,rb=ra.fillna(0),rb.fillna(0); R=pair(i,s,ra,rb,tb,1); al=pd.Series(1.,i); al.iloc[-1]=0; RA=pair(i,al,ra,rb,tb,1)
    print(nm,i[0].date(),len(i),'on share %.2f'%s.mean(),'rule main %.2f (%.2f) fall %.2f'%stat(R.main),'| 2022 on %.2f (%.2f) %.2f'%stat(R.main,'2022'),'| x2 %.2f (%.2f) %.2f'%stat(pair(i,s,ra,rb,tb,1,k=2.).main),'| drift',stat(R.drift),'| always held',stat(RA.main),years(R.main),'always',years(RA.main)); R.main.to_csv(f"daily_{nm.split()[0]}{'_u' if 'un' in nm else ''}.csv")
    if nm=='Canada hedged':
        fs=pd.Series((1+p.fr).cumprod().values,ix).reindex(i,method='ffill').pct_change().fillna(0); m=-fs+tb-.0145*d/365; g=(rb-m); y=(i[-1]-i[0]).days/365.25; print('  BITI.TO real less model %.2f (%.2f) link %.4f'%(100*g.sum()/y,100*g.std()*len(g)**.5/y,np.corrcoef(rb,m)[0,1]),years(g))
        cs=pd.Series(p.S.values,ix).reindex(i,method='ffill').pct_change().fillna(0); g=ra-cs+.015*d/365; print('  BTCC.TO real less model(1.5%% fee) %.2f'%(100*g.sum()/y),years(g))
    cm=pd.concat([R.main,pair(ix,w,C,B,p.tb,1).main.reindex(i)],axis=1).dropna(); print('  monthly link with US pair %.2f'%cm.groupby(cm.index.to_period('M')).sum().corr().iloc[0,1],'US pair same days',stat(cm.iloc[:,1]))
# ether
e=panel('ETH'); ei=e.index; es=state(e.yb,e.rf); ew=es.shift(1).fillna(0); ew.iloc[-1]=0; f2=lambda f:f*e.days/365
mC2=e.S.pct_change().fillna(0)-f2(.0025); m1=-e.fr+e.tb-f2(.0095); m2=-2*e.fr+e.tb-f2(.0095)
def rr(s,c='adj'): v=yh(s,c).reindex(ei); return v/v.shift(1)-1
rE,rH,r1=rr('ETHA','close'),rr('ETHD'),rr('SETH')
for n,r,m in(('ETHA',rE,mC2),('ETHD',rH,m2),('SETH',r1,m1)):
    j=r.notna(); g=(r-m)[j]; y=(ei[j][-1]-ei[j][0]).days/365.25; print(n,'real less model %.2f (%.2f) link %.4f'%(100*g.sum()/y,100*g.std()*len(g)**.5/y,np.corrcoef(r[j],m[j])[0,1]),years(g))
print('ether basis less bills when on',{int(a):round(100*float(((e.yb-e.rf)[g.index][ew[g.index]>0]).mean()),1) for a,g in e.groupby(ei.year)},'on',{int(a):round(float(g.mean()),2) for a,g in ew.groupby(ei.year)})
i2=ei[ei>='2024-07-24']; X=lambda s,i:s[i]
for nm,sh,l in(('ETHD 2:1',mix(rH,m2),2),('SETH 1:1',mix(r1,m1),1)):
    R=pair(i2,ew[i2],mix(rE,mC2)[i2],sh[i2],e.tb[i2],l); print('T4',nm,'real from Jul 2024',stat(R.main),'x2',stat(pair(i2,ew[i2],mix(rE,mC2)[i2],sh[i2],e.tb[i2],l,k=2.).main),'drift',stat(R.drift),years(R.main))
for nm,sh,l in(('-2x',m2,2),('-1x, real SETH where it exists',mix(r1,m1),1)):
    R=pair(ei,ew,mix(rE,mC2),sh,e.tb,l); print('T4 long',nm,stat(R.main),'2022 on',stat(R.main,'2022'),'2023 on',stat(R.main,'2023'),years(R.main)); 
    if l==1: R.main.to_csv('daily_ether.csv'); bb=pair(ix,w,C,B,p.tb,1).main; q=pd.concat([bb,R.main],axis=1).dropna(); print(' link BTC ETH pair months %.2f'%q.groupby(q.index.to_period('M')).sum().corr().iloc[0,1],'half in each',stat(q.mean(1),'2022'))
