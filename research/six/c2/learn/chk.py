import sys; sys.argv=['final.py','none']; 
from final import *
F=pickle.load(open('/tmp/c2learn/fits.pkl','rb')); f=F['btc']; t=f['t'].values.astype('datetime64[ns]'); o,_=forecast(F,'btc',1); eb,es=waits(f,o,'btc'); r,_,ir,ix,Q=btcset('oracle'); w,V,p=Q[0],Q[3],Q[4]; st=pd.DatetimeIndex(ix[0]+np.arange(len(w))*pd.Timedelta('6h')).as_unit('ns')
i=np.searchsorted(t,st.values); i=np.minimum(i,len(t)-1); m=(st>='2018-03-01')&(st<'2022'); d=np.log(p[:-1])[m]-f['p'][i][m]; print('engine price against minute price at the same stamp: mean',np.nanmean(d)*1e4,'spread bp',np.nanstd(d)*1e4)
for k in(-1,1): j=np.clip(i+k,0,len(t)-1); print('shift',k,'h spread',np.nanstd(np.log(p[:-1])[m]-f['p'][j][m])*1e4)
q=orders(p,w,V,ir*365,4,365.,*S0.FEE['btc'],.02); dq=np.diff(w,prepend=0); big=m&(np.abs(dq)>.02); 
def G(q,s): e=np.where(q[s]>0,eb[i[s]],es[i[s]]); g=(f['p5'][i[s]]-f['p5'][e])*q[s]; return f'n {s.sum()} turnover {np.abs(q[s]).sum()/3.84:.2f} gain {g.sum()/3.84*100:+.3f} ({pd.Series(g).groupby(np.asarray(st[s].to_period("M"))).sum().std()*46**.5/3.84*100:.3f})'
print('weight steps over .02',G(dq,big)); print('ledger orders on those bars',G(q,big&(q!=0)),'| sign agrees',(np.sign(q[big&(q!=0)])==np.sign(dq[big&(q!=0)])).mean()); print('ledger orders elsewhere',G(q,m&(q!=0)&~big)); print('all weight steps',G(dq,m&(dq!=0)))
