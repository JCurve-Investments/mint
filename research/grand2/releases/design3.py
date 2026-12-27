"""Design to 2022: price-confirmed rule, staying out, Fed days, placebo and planted effect."""
from design import *
O=json.load(open('out/design.json'))
def confirmed(c,m,A,h,mv,d=1,lo=None):
    f1=ret(A,m.i,0,1); p=-np.sign(m.s).values; k=(p*f1>=mv)&(p!=0); r=ret(A,m.i,d,d+h); co=fee(c)+slip(A,m.i,d,c); return k&np.isfinite(r),p*r,co
def fed():
    j=pd.read_csv(P+'fed/shocks_fed_jk_t.csv'); j['t']=pd.to_datetime(j.start).dt.tz_localize('America/New_York').dt.tz_convert('UTC'); return j[(j.t>='2017-08-20')&(j.t<'2025-07-01')].reset_index(drop=True)
def stayout(lo,hi,A,cost=True):
    t=pd.concat([fam('CPI+NFP').t,fed().t]).drop_duplicates().sort_values(); t=t[(t>=lo)&(t<hi)].reset_index(drop=True); i=ix(t); C=A[3]
    day=pd.date_range(max(pd.Timestamp(lo),pd.Timestamp('2017-09-17',tz='UTC')),hi,freq='D',inclusive='left'); q=ix(day); px=C[q-1].astype(float); sg=pd.Series((px>C[np.clip(q-1-43200,0,None)]).astype(float),index=day)
    pos=.5*sg.reindex(t.dt.floor('D')).values; r=ret(A,i,-1,60); co=fee('BTC')+slip(A,i,-1,'BTC'); yrs=(day[-1]-day[0]).days/365.25
    full=1e4*np.diff(np.log(px)); sp=.5*sg.values[:-1]*full; tot_var=np.nansum(sp**2)/yrs; ev=pos*r; ev=np.where(np.isfinite(ev),ev,0); c=np.where(pos>0,pos*co,0)
    m,se,n=cl(ev,t); return dict(events_a_year=n/yrs,in_market=float((pos>0).mean()),lost_return_pts=float(ev.sum()/yrs/100),se_pts=float(se*n/yrs/100),cost_pts=float(c.sum()/yrs/100),share_of_variance=float((ev**2).sum()/yrs/tot_var),book_vol=float((tot_var**.5)/100))
if __name__=='__main__':
    A=arr('BTC')
    for c in ('BTC','PAXG'):
        B=arr(c)
        for f in ('CPI','NFP','CPI+NFP','all'):
            _,m=rows(c,f); m=m[m.t<SPLIT].reset_index(drop=True)
            for mv in (1e-9,20):
                for h in (30,240,1440):
                    k,x,co=confirmed(c,m,B,h,mv); 
                    if k.sum()<12: continue
                    g=cl(x[k],m.t[k]);n=cl((x-co)[k],m.t[k]); O[f'H8_{c}_{f}_{round(mv)}_{h}']=[float(z) for z in (*g,*n[:2])]; print(c,f,'move>=',round(mv),'hold',h,'n',g[2],'gross %.0f (%.0f) net %.0f (%.0f) t %.2f'%(g[0],g[1],n[0],n[1],n[0]/n[1]))
    # Fed
    F=fed(); D=F[F.t<SPLIT].reset_index(drop=True); i=ix(D.t); s=D.pc1/D.pc1.std()
    for c in ('BTC','PAXG'):
        B=arr(c); print('Fed',c,' '.join(f"{h}:{x[0]:.0f}({x[1]:.0f})" for h in (0,1,2,5,15,30,60,240,1440) for x in [slope(s,ret(B,i,-1,h),D.t)]),'n',slope(s,ret(B,i,-1,60),D.t)[2]); 
        O[f'{c}_fed']={h:[float(z) for z in slope(s,ret(B,i,-1,h),D.t)] for h in (0,1,2,5,15,30,60,240,1440)}
        for h in (30,240,1440):
            r=ret(B,i,21,21+h); x=-np.sign(s)*r; y=np.sign(ret(B,i,0,1))*ret(B,i,1,1+h); print('  after +21, hold',h,np.round(cl(x,D.t),1),'price only +1',np.round(cl(y,D.t),1)); O[f'{c}_fed_trade_{h}']=[*map(float,cl(x,D.t)),*map(float,cl(y,D.t))]
    for lo,hi in (('2017-09-17','2020-01-01'),('2020-01-01','2023-01-01')): z=stayout(pd.Timestamp(lo,tz='UTC'),pd.Timestamp(hi,tz='UTC'),A); O['H7_'+lo[:4]]=z; print('stay out',lo,{k:round(v,3) for k,v in z.items()})
    # placebo and planted: one week earlier, same clock, no big release that day
    big=set(fam('CPI+NFP').t.dt.date)|set(fed().t.dt.date); _,m=rows('BTC','CPI+NFP'); m=m[m.t<SPLIT]; t=m.t.dt.tz_convert('America/New_York').dt.tz_localize(None)-pd.Timedelta(days=7); t=t.dt.tz_localize('America/New_York').dt.tz_convert('UTC'); q=m.assign(t=t)[~t.dt.date.isin(big).values].reset_index(drop=True); i=ix(q.t)
    for h in (30,240,1440):
        r=ret(A,i,1,1+h); a=cl(-np.sign(q.s)*r,q.t); b=cl(-np.sign(q.s)*(r-30*q.s),q.t); f1=ret(A,i,0,1); po=cl(np.sign(f1)*r,q.t); O[f'placebo_{h}']=[*map(float,a),*map(float,b[:2]),*map(float,po[:2])]; print('placebo hold',h,np.round(a,1),'planted 30bp per unit',np.round(b,1),'price only',np.round(po,1))
    json.dump(O,open('out/design.json','w'),indent=0)
