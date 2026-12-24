from eng import *;import a1,os,json
own=pd.read_csv('own.csv',index_col=0,parse_dates=True);w=pd.read_csv('w.csv',index_col=0,parse_dates=True).iloc[:,0];wg=pd.read_csv('wg.csv',index_col=0,parse_dates=True).iloc[:,0]
cr=pd.read_pickle('crash.pkl');cr=cr[cr.ts>=1577750400000].copy()
# ---- minute marks of the crash book (share of account), by month; hourly worst kept
D='/home/user/w/data/r2/forced2/';hr={}
def ff(x):return pd.Series(x.astype('f8')).ffill().bfill().values
H0=pd.date_range('2020-01-01','2025-07-01 00:00',freq='h',tz='UTC');realz=pd.Series(0.,H0);low=pd.Series(0.,H0);endm=pd.Series(0.,H0);expo=pd.Series(0.,H0);minfall={}
cum=0.
for m,q in cr.groupby(pd.to_datetime(cr.ts,unit='ms').dt.strftime('%Y-%m')):
    f=D+f'b_{m}.npy'
    if m<'2020-01' or not os.path.exists(f):continue
    A=np.load(f,mmap_mode='r');J=json.load(open(f[:-3]+'json'));ix={s:i for i,s in enumerate(J['syms'])};n=A.shape[1];tot=np.zeros(n+1500);ex=np.zeros(n+1500)
    for r in q.itertuples():
        a=int((r.ts-J['t0'])//60000);z=int((r.tx-J['t0'])//60000);e=min(z,n);c=ff(np.array(A[ix[r.sym],a:e,3]))/r.e-1-.001
        tot[a:e]+=r.w*c;ex[a:e]+=r.w
        if z<n+1500:tot[z:]+=r.w*r.v
    tm=pd.to_datetime(J['t0']+60000*np.arange(n+1500),unit='ms',utc=True);s=pd.Series(tot,tm);pk=np.maximum.accumulate(np.maximum(tot,0));minfall[m]=(100*(pk-tot).max(),str(tm[(pk-tot).argmax()])[:16],100*ex.max())
    g=s[:n].groupby(tm[:n].ceil('h'));lo=g.min()+cum;la=g.last()+cum;low=low.where(~low.index.isin(lo.index),lo.reindex(low.index));endm=endm.where(~endm.index.isin(la.index),la.reindex(endm.index));cum+=s.iloc[-1]
    expo.loc[expo.index.isin(lo.index)]=pd.Series(ex[:n],tm[:n]).groupby(tm[:n].ceil('h')).max().reindex(expo.index).dropna()
    # months without fills: carry forward later
    realz.loc[lo.index[-1]]=cum
print('minute falls of crash book alone',sorted(minfall.items(),key=lambda x:-x[1][0])[:6],'total',cum/5.5*100)
filled=set(minfall);mk=endm.index.tz_localize(None).to_period('M').astype(str);
prev=0.;E=endm.values.copy();L=low.values.copy();last=0.
for i,(m,ed) in enumerate(zip([ (x-pd.Timedelta('1min')).strftime('%Y-%m') for x in endm.index.tz_localize(None)],E)):
    if m not in filled:E[i]=last;L[i]=last
    else:last=E[i]
crash_end=pd.Series(E,endm.index);crash_low=pd.Series(L,endm.index);crash_end.to_csv('crash_h.csv')
# ---- hourly equity of CORE, clock 16:00 NY
P=CB.c.reindex(H0,method='ffill');PL=CB.l.reindex(H0,method='ffill') if 'l' in CB else P;print(CB.columns.tolist())
ny=H0.tz_convert('America/New_York');day=pd.DatetimeIndex((ny+pd.Timedelta(hours=8)).tz_localize(None)).normalize()     # hour ending 16:00 belongs to its own day; 17:00 to the next
day=pd.DatetimeIndex((ny+pd.Timedelta(hours=8)-pd.Timedelta(seconds=1)).tz_localize(None)).normalize()
g=pd.read_csv('GLD_ohlc.csv',index_col=0,parse_dates=True);gl=g.low/g.close.shift(1)-1;go=g.open/g.close.shift(1)-1
p16=at(16);R=reserve();na=R['net'].reindex(CAL).ffill().fillna(0)
def path(kind,crash=1.,lowmode=True):
    eq=1.;out=[];lows=[];ce=crash_end.values;cl=crash_low.values;pv=P.values;pl=PL.values
    idx=pd.Series(range(len(H0)),H0).groupby(day).agg(['min','max'])
    c0=0.;closes={}
    for d,(a,b) in idx.iterrows():
        if d<T('2020-01-01') or d>T('2025-06-30'):continue
        y=d-pd.Timedelta(days=1);hb=.3*w.get(y,0);hg=.3*wg.get(y,0);dn=.2*na.get(y,0)+.3*(1-w.get(y,0))*na.get(y,0);p0=p16.get(y,np.nan)
        if p0!=p0:continue
        rest=own.core[d]-own.crash[d]                          # all else of the day, booked at 16:00
        for i in range(a,b+1):
            hh=ny[i].hour;gm=0.
            if d in gl.index and 10<=hh<=16:gm=gl[d]
            m=(hb+dn)*(pv[i]/p0-1)+crash*(ce[i]-c0);ml=(hb+dn)*(pl[i]/p0-1)+crash*(cl[i]-c0)+hg*min(gm,0)
            out.append((H0[i],eq*(1+m),eq*(1+ml)))
        eq*=1+rest+crash*(ce[b]-c0);c0=ce[b];out[-1]=(out[-1][0],eq,out[-1][2]);closes[d]=eq
    o=pd.DataFrame(out,columns=['t','end','low']).set_index('t');return o,pd.Series(closes)
o,cl=path('core');pk=np.maximum.accumulate(np.r_[1.,o.end.values])[1:];dc=100*(1-cl/np.maximum(cl.cummax(),1))
print('CORE aligned clock, crash marked open: close fall',dc.max(),dc.idxmax(),stats(cl.pct_change().fillna(cl.iloc[0]-1)))
fe=100*(1-o.end.values/pk);fl=100*(1-o.low.values/pk);print('hourly ends fall',fe.max(),o.index[fe.argmax()],'| hourly lows (BTC low, crash minute low, GLD day low together)',fl.max(),o.index[fl.argmax()])
pkc=cl.cummax().reindex(day[H0.get_indexer(o.index)]-pd.Timedelta(days=1)).fillna(1).values;x=100*(1-o.low.values/pkc);print('lows against highest close',np.nanmax(x))
s=pd.Series(100*(o.low.values/cl.shift(1).reindex(day[H0.get_indexer(o.index)]).fillna(1).values-1),o.index);dd_=s.groupby(day[H0.get_indexer(o.index)]).min();print('worst intraday loss from last close',dd_.nsmallest(8).round(2).to_dict())
o2,cl2=path('core',0.);pk=np.maximum.accumulate(np.r_[1.,o2.end.values])[1:];print('without crash: hourly low fall',(100*(1-o2.low.values/pk)).max(),'close',(100*(1-cl2/cl2.cummax())).max())
s0=pd.Series(100*(o2.low.values/cl2.shift(1).reindex(day[H0.get_indexer(o2.index)]).fillna(1).values-1),o2.index).groupby(day[H0.get_indexer(o2.index)]).min()
print('on worst days, low with / without crash orders',{str(d.date()):(round(dd_[d],2),round(s0[d],2)) for d in dd_.nsmallest(10).index})
cl.pct_change().fillna(cl.iloc[0]-1).to_csv('core_aligned.csv')
