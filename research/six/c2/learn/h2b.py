"""turnover, ceilings, years to learn, MINT's own orders. python3 h2b.py table|replay a b"""
import sys; B_=sys.argv[1:]; sys.argv=['h2.py','none']; from h2 import *; import pickle
LN=2*np.log(20); yrs=lambda ir: LN/ir**2 if ir>0 else np.inf
if B_[0]=='table':
    F=pickle.load(open('/tmp/c2learn/fits.pkl','rb'))
    for s,a,b,ppy in(('btc','2018','2022',365),('xauusd','2009-06','2017',252)):
        r,l,ir,ix,Q=btcset('oracle') if s=='btc' else goldset(s,'oracle'); w=(Q[0].reshape(-1,4) if s=='btc' else Q[4].reshape(-1,1)); k=w.shape[1]; w=w[:len(r)]; m=(ix>=T(a))&(ix<T(b)); e=(r-ir)[m]; S=e.mean()/e.std()*ppy**.5
        fl=w.reshape(-1); mm=np.repeat(m,k)[:len(fl)]; d=np.abs(np.diff(fl,prepend=0))[mm]; yrs_=m.sum()/ppy; t=d.sum()/yrs_; n=(d>.02).sum()/yrs_; print('\n==',s,a,'to',b,f'engine ratio {S:.2f}, swing {e.std()*ppy**.5*100:.1f}%, orders a year {n:.0f}, turnover a year {t:.1f}, cost a year at {"12" if k==4 else "2"} bp a round trip {t*(6 if k==4 else 1)/100:.2f} points')
        q=score(r,l,ir,ix,T(a),T(b),ppy); g=er(q['x'],q['ix'],'M',ppy); print(f'perfect swing for 20 days: worth {g[0]:+.2f} ({g[1]:.2f}) points')
        f=F[s]; p=f['p5']; n_=len(p); tt=f['t']; from numpy.lib.stride_tricks import sliding_window_view as sl; c=22 if k==1 else 24; W=sl(p,c); j=np.arange(len(W)); mm2=(tt[:len(W)]>=T(a))&(tt[:len(W)]<T(b)); best=.5*((W[:,0]-W.min(1))+(W.max(1)-W[:,0]))[mm2].mean()*1e4; sdw=np.diff(p).std()*1e4; print(f'perfect best hour of the next day: {best:.0f} bp a unit = {best*t/100:.2f} points a year; one hour swing {sdw:.0f} bp')
        print(f'years to learn: direction, ratio .85 against 0: {yrs(.85):.1f}; ratio {S:.2f}: {yrs(S):.1f}; swing to 10%: {.5/.01/(ppy*(24*12 if k==4 else 23*12)*.25):.3f} (quarter of looks counted, fat tails); ')
if B_[0]=='replay':
    F=pickle.load(open('/tmp/c2learn/fits.pkl','rb'))
    for s,a,b in(('btc',B_[1],B_[2]),('xauusd',B_[3],B_[4])):
        f=F[s]; o,_=forecast(F,s,1); eb,es=waits(f,o,s); t=f['t']
        if s=='btc': r,l,ir,ix,Q=btcset('oracle'); w=Q[0]; st=ix[0]+np.arange(len(w))*pd.Timedelta('6h'); k=4
        else: r,l,ir,ix,Q=goldset(s,'oracle'); w=Q[4]; st=(ix[:len(w)]+pd.Timedelta('16h')).tz_localize(NY).tz_convert('UTC').tz_localize(None); k=1
        d=np.diff(w,prepend=0); m=(np.abs(d)>.02)&(st>=T(a))&(st<T(b)); i=np.searchsorted(t.values.astype('datetime64[ns]'),np.asarray(st[m],dtype='datetime64[ns]')); dt=(t.values.astype('datetime64[ns]')[np.minimum(i,len(t)-1)]-np.asarray(st[m],dtype='datetime64[ns]'))/np.timedelta64(1,'h'); ok=(i<len(t))&(dt<=4); i=i[ok]; q=d[m][ok]; e=np.where(q>0,eb[i],es[i]); g=(f['p5'][i]-f['p5'][e])*q*1e4; Y_=(T(b)-T(a)).days/365.25; print(f'{s} {a} to {b}: real orders {len(q)}, turnover {np.abs(q).sum()/Y_:.1f} a year, gain {g.sum()/Y_/100:+.3f} ({g.std()*len(g)**.5/Y_/100:.3f}) points a year, {g.sum()/np.abs(q).sum():+.1f} bp a unit, waited {(e>i).mean():.2f} of orders')
