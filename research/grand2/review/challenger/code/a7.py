import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('a5.py').read().split('# ---- money used')[0])
R0=own;p=b.values;W=np.zeros((4,len(p)))
for h in range(4):
    q=b.iloc[h::4];w=book(q,q,np.ones(len(q),bool),200);x=np.full(len(p),np.nan);x[h::4]=w.values;W[h]=pd.Series(x).ffill().fillna(0)
W=pd.Series(W.mean(0),b.index)
ch=pd.read_csv('crash_h.csv',index_col=0,parse_dates=True).iloc[:,0];H=pd.date_range('2020-01-01 01:00','2025-07-01',freq='h',tz='UTC')
# crash low by hour: rebuild from a4's store
exec(open('a4.py').read().split('# ---- hourly equity of CORE')[0].split('import a1,os,json')[1].replace("pd.read_csv('own.csv',index_col=0,parse_dates=True)","own"),globals()) if False else None
import json,os
src=open('a4.py').read().split('# ---- hourly equity of CORE')[0]
with contextlib.redirect_stdout(io.StringIO()):exec(src)
own=R0;P=CB.c.reindex(H,method='ffill').values;PL=CB.l.reindex(H,method='ffill').values;ce=crash_end.reindex(H).values;cl=crash_low.reindex(H).values
g=pd.read_csv('GLD_ohlc.csv',index_col=0,parse_dates=True);gl=g.low/g.close.shift(1)-1
def utc(a,daily,crash=1.):
    """a: share of exchange MINT (coin half a/2). daily: whole return without crash orders"""
    eq=1.;pk=1.;pc=1.;mf=0;hf=0;c0=0.;cf=0;wd=[];s0=float(CB.c.asof(T('2020-01-01',tz='UTC')))
    for i,d in enumerate(daily.index):
        w0=[W.get(d+pd.Timedelta(hours=6*j),0) for j in range(4)];p0=s0;acc=0.;lo_=9
        wp=wgx.get(d-pd.Timedelta(days=1),0);gg=gl.get(d,0.)
        for h in range(24):
            j=24*i+h;q=a/2*w0[h//6];m=acc+q*(P[j]/p0-1);l=acc+q*(PL[j]/p0-1)
            if h%6==5:acc=m;p0=P[j]
            e=eq*(1+m+crash*(ce[j]-c0));z=eq*(1+l+crash*(cl[j]-c0)+(a/2*wp*min(gg,0) if 14<=h<=20 else 0));mf=max(mf,1-z/pk);hf=max(hf,1-e/pk);pk=max(pk,e) if h<23 else pk;lo_=min(lo_,z/eq-1)
        s0=P[24*i+23];j=24*i+23;eq*=1+daily.iloc[i]+crash*(ce[j]-c0);c0=ce[j];pk=max(pk,eq);pc=max(pc,eq);cf=max(cf,1-eq/pc);wd.append(lo_)
    wd=pd.Series(wd,daily.index);return dict(close=round(100*cf,2),hourly=round(100*hf,2),lows=round(100*mf,2),worst_day_low=(round(100*wd.min(),2),str(wd.idxmin().date())))
m2=m200.reindex(k.index);print('GROWTH',utc(.9,.9*m2));print('MINT200',utc(1.,m2,0));print('GROWTH half crash',utc(.9,.9*m2,.5));print('MINT200 + crash from pair money',utc(1.,m2-.0025/365))
print('<1% hindsight mix',utc(.1,.1*m2+.7*own.reserve+.05*own.shrix+.05*t),stats(.1*m2+.7*own.reserve+.05*own.shrix+.05*t+k,t));print('  crash orders off, dollars idle',stats(.1*m2+.7*own.reserve+.05*own.shrix+.05*t,t))
for a,r_,c_ in((.1,.6,.2),(.3,.4,.2)):
    x=a*own.reg200+r_*own.reserve+c_*own.shrix;xl=a*own.reg200+r_*(t+own.reserve-t-(own.reserve-t).mean()+.68/36500)+c_*(own.shrix-(own.shrix-t).mean()+2.5/36500);print(f'{a:.0%} trend',stats(x+k,t),utc(a,x),'knowable',stats(xl+.5*k,t));y=(x+k).copy();y[T('2024-08-05')]-=.19*c_;print('   SHRIX -19% season',stats(y,t))
print('crash book alone on dollars, 10%',utc(0.,0*k))
# reserve: timing of the entry signal only (returns always at 16:00)
import eng
def sigonly(clock,s=0,seed=0):
    A=eng.at(16);o=eng.at;q=eng.reserve(clock=clock)          # wants from another clock
    R=eng.reserve();w=q.want.values;act=np.r_[0,w[:-1]]>0;pure=np.where(act,.5*(R.lo+R.sh)-R.y,0.)-q.cost.values;x=pd.Series(pure,R.index);return round(yr(x['2020':]),2),round(yr(x['2022':]),2)
print('reserve, signal seen at 14,15,16,17 h, true returns',{h:sigonly(h) for h in(14,15,16,17)})
