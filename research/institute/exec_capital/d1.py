from lib import *
M=real(); c={}; I=targets(M,XR,'E1',c); r,L,S,H,O=ex(M,I); Z=np.load('/tmp/bn1m/min.npz'); C=Z['c']; t0=int((pd.Timestamp('2017-08-17')-RD[0]).total_seconds()//3600); o=pd.DataFrame(O,columns='i kind net perp coin P E fee slip'.split()); o['day']=(o.i//24).astype(int); o['date']=RD[o.day.clip(upper=len(RD)-1)]
dv=pd.Series(Z['s']).groupby(np.arange(len(Z['s']))//1440).sum().values; adv=np.full(len(RD)+1,1e7); q=pd.Series(dv).rolling(20,min_periods=1).median().values; adv[t0//24+1:t0//24+1+len(q)]=np.maximum(q,1e7)[:len(adv)-t0//24-1]      # median of the last 20 finished days
g=pd.read_csv('/tmp/e8/raw/y_GLD.csv',index_col=0,parse_dates=True); g.index=g.index.normalize(); g=g[g.index<'2025-07-01']; gad=(g.close*g.volume).rolling(20).median().reindex(RD,method='ffill').values; gadv=np.r_[gad,gad[-1]]; np.savez('/tmp/bn1m/adv.npz',adv=adv,gadv=gadv)
b=o[(o.kind==0)].copy(); b=b[b.net.abs()>1e-6]; i=b.i.astype(int).values; sg=np.sign(b.net.values); mi=(i-t0)*60-1; on1=mi>=0; k=C[np.clip(mi,0,None)]; print('minute price against engine price at decision: median, 99% gap in bp',np.nanpercentile(np.abs(k/b.P.values-1)[on1]*1e4,[50,99]))
for d in (1,5,15,30,60,360): b[f'd{d}']=np.where(on1,C[np.clip(np.clip(mi,0,None)+d,0,len(C)-1)]/k-1,(M.p[np.minimum(i+d//60,len(M.p)-1)]/M.p[i]-1) if d>=60 else np.nan)
for n_,h in (('before6',-6),('n24',24),('n72',72),('n168',168)): j=np.clip(i+h,0,len(M.p)-1); b[n_]=(M.p[j]/M.p[i]-1)*(1 if h>0 else 1); 
b['before6']=M.p[i]/M.p[np.maximum(i-6,0)]-1
def block(v,day,n,w):    # points a year with 91-day block error
    z=np.bincount(day-w,weights=v,minlength=n)[:n]; s=100*365*z.mean(); ix=eng.cb(n,2000,seed=7); return s,(100*365*z[ix].mean(1)).std()
rows=[]
for a,e in (('2015-10-01','2025-06-26'),('2017-08-18','2025-06-26'),('2020-01-01','2025-06-26')):
    u=b[(b.date>=a)&(b.date<=e)]; w=(pd.Timestamp(a)-RD[0]).days; n=(pd.Timestamp(e)-pd.Timestamp(a)).days+1; y=n/365; tp=u.net.abs()
    print(a,'orders a year',round(len(u)/y),'turnover (x account a year)',round(tp.sum()/y,2),'median size %',round(100*tp.median(),2),'90% size',round(100*tp.quantile(.9),2),'fee',round(100*u.fee.sum()/y,3),'slip',round(100*u.slip.sum()/y,3),'slip bp',round(1e4*u.slip.sum()/tp.sum(),1)); rows.append((a,'fee',100*u.fee.sum()/y,0)); rows.append((a,'spread and slip as charged',100*u.slip.sum()/y,0))
    P0=M.p[w*24:(w+n)*24+1]
    for d in ('d1','d5','d15','d30','d60','d360','n24','n72','n168'):
        if u[d].isna().any(): continue
        hh={'d1':1/60,'d5':5/60,'d15':.25,'d30':.5,'d60':1,'d360':6,'n24':24,'n72':72,'n168':168}[d]; drift=(P0[-1]/P0[0])**(hh/(24*n))-1; drift=np.mean(np.diff(P0)/P0[:-1])*hh
        v=(u.net*u[d]).values; s,er=block(v,u.day.values,n,w); s2,er2=block((u.net*(u[d]-drift)).values,u.day.values,n,w); B=u.net>0; bb=lambda m:1e4*(u.net[m]*u[d][m]).sum()/u.net[m].abs().sum(); eqw=1e4*(np.sign(u.net)*u[d]).mean()
        rows.append((a,'delay '+d,s,er)); print(f'  {d:5s} cost {s:+.3f} ({er:.3f})  less drift {s2:+.3f} ({er2:.3f})  bp all {bb(u.net!=0):+.1f} buys {bb(B):+.1f} sells {bb(~B):+.1f}; days with orders t(clustered) {s/er:+.1f}; new targets only {1e4*(u.net[tp>.004]*u[d][tp>.004]).sum()/tp[tp>.004].sum():+.1f}')
    print('  move in the 6 h before, signed with order, bp:',round(1e4*(u.net*u.before6).sum()/tp.sum(),1))
    for A in (1e4,1e6,1e8): im=I.vb[(u.i//6).astype(int).clip(upper=len(I.vb)-1)]*np.sqrt(tp*A/adv[u.day]); s=100*(im*tp).sum()/y; rows.append((a,f'impact {A:.0e}',s,0)); print(f'  impact account {A:.0e}: {s:.3f} a year, {1e4*(im*tp).sum()/tp.sum():.1f} bp, largest order {tp.max()*A:.0f} $, largest share of day {(tp*A/adv[u.day]).max():.4f}')
    # yearly
    print('  60 min cost by year',{k:round(100*v,2) for k,v in (u.net*u.d60).groupby(u.date.dt.year).sum().items()})
# largest one-minute-bar high-low at decision minutes as a hint of spread
hl=Z['hl']; print('high-low of the minute after the decision, median bp by year',(pd.Series(hl[np.clip(mi[on1]+1,0,None)]*1e4).groupby(b.date[on1].dt.year.values).median()).round(1).to_dict())
G=o[o.kind==3].copy(); gp=M.g.reindex(RD); 
for a in WINS:
    u=G[(G.date>=a)&(G.date<='2025-06-26')]; y=won(a).sum()/365; ses=np.flatnonzero(I.ses); dec=u.day.values-1; nx=ses[np.minimum(np.searchsorted(ses,dec,'right'),len(ses)-1)]; mv=I.pg[nx]/I.pg[dec]-1; op=g.open.reindex(RD).values[nx]*np.exp(.004/365*nx)/I.pg[dec]-1; n=won(a).sum(); w=(pd.Timestamp(a)-RD[0]).days
    print('GOLD',a,'orders a year',round(len(u)/y,1),'turnover',round(u.net.abs().sum()/y,2),'cost',round(100*u.fee.sum()/y,3),'next open',*np.round(block(u.net.values*op,u.day.values,n,w),3),'next close',*np.round(block(u.net.values*mv,u.day.values,n,w),3),[f'impact {A:.0e} {100*(.01*np.sqrt(u.net.abs()*A/gadv[u.day])*u.net.abs()).sum()/y:.4f}' for A in (1e4,1e6,1e8)])
pd.DataFrame(rows,columns='start item points err'.split()).to_csv('out_d1.csv',index=False,float_format='%.4f'); b.to_csv('/tmp/bn1m/orders.csv',index=False)
# hindsight: orders that reverse within a day
w=b.sort_values('i'); x=w.net.values; T_=w.i.values; tot=np.abs(x).sum(); left=x.copy(); 
for j in range(len(x)):
    k=j+1
    while k<len(x) and T_[k]-T_[j]<=24 and abs(left[j])>0:
        if left[k]*left[j]<0: m_=min(abs(left[j]),abs(left[k])); left[j]-=np.sign(left[j])*m_; left[k]-=np.sign(left[k])*m_
        k+=1
rv=(np.abs(x)-np.abs(left)); y=len(RD)/365; print('turnover that is undone within a day %',100*rv.sum()/tot,'its cost a year',100*(rv/np.abs(x)*(w.fee+w.slip).values).sum()/y)
