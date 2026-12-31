"""after the exam: where S2's income comes from, delay, stale prices, link with E1"""
import sys; sys.argv=['x','all']; from s2 import *
A=at(P,G.index,'16h',0); d=np.log(A/G); x=d-d.rolling(60,min_periods=30).median(); rg=px('GLD').close.reindex(G.index).pct_change()
def st(th=.005,side='both',T=20):
    z=x.values;w=np.zeros(len(z));s=0;t=0
    for i in range(len(z)):
        if s==0 and z[i]==z[i]:
            if z[i]<-th and side!='sell':s=1;t=i
            elif z[i]>th and side!='buy':s=-1;t=i
        elif s!=0 and (s*z[i]>=0 or i-t>=T): s=0
        w[i]=s
    return pd.Series(w,G.index)
def run(hh,th=.005,side='both',cost=.0012,lagd=0,noise=False):
    a=at(P,G.index,hh,0); 
    if noise: # worse price: highest (buy) of the next two hourly closes is approximated by the later stamp
        pass
    w=st(th,side); wp=w.shift(1+lagd).fillna(0); w=w.shift(lagd).fillna(0); return wp*(a.pct_change()-rg)-(w-wp).abs()*cost-wp.abs()*.003/252,wp
def rep(nm,r,I=slice(None)):
    o=[]
    for a,b in(('2020-08','2023-12'),('2024-01','2025-06')):
        q=r[a:b]; m=q.groupby(q.index.to_period('M')).sum(); o.append('%+.2f (%.2f)'%(25200*q.mean(),1200*m.std()/len(m)**.5))
    print('%-34s dev %s exam %s'%(nm,*o))
for hh in('16h','17h','18h','19h','20h','23h'): rep('token leg at '+hh+' (gold valued 16:00)',run(hh)[0])
# next morning, gold leg at GLD open 09:30, token 10:00
o=px('GLD').open.reindex(G.index); gl=px('GLD').close.reindex(G.index); a10=at(P,G.index,'10h',0); w=st(); w1=w.shift(1).fillna(0); wp=w1.shift(1).fillna(0); r=wp*(a10.pct_change()-o.pct_change())-(w1-wp).abs()*.0012-wp.abs()*.003/252; rep('both legs next morning',r)
r,wp=run('17h'); 
for c in(.0018,.0024,.003): rep('cost %.2f%% one way'%(100*c),run('17h',cost=c)[0])
print('break-even one-way cost %% dev/exam',[round(100*(.0012+r[a:b].sum()/((wp.shift(-1).fillna(0)-wp).abs()[a:b].sum())),3) for a,b in(('2020','2023'),('2024','2025'))])
print('by half-year',{str(k):round(100*v,1) for k,v in r.groupby([r.index.year,(r.index.month>6)*1]).sum().items()})
pl=A17=at(p,G.index,'17h',0); st_=(pl.values==at(p,G.index,'16h',0).values); print('token price unchanged 16:00->17:00 on %.0f%% of days; on entry days %.0f%%'%(100*st_.mean(),100*st_[(st().diff().abs()>0).values].mean()))
# tether: share of the gap due to tether
u=np.log(at(usdt,G.index,'16h',0)); print('link of gap with tether',round(x.corr(u),2)); 
w0=wp.copy(); t_=(w0!=w0.shift()).cumsum(); tr=pd.DataFrame(dict(w=w0,r=r)); tr=tr[tr.w!=0].groupby(t_[w0!=0]).agg(s=('w','first'),n=('r','size'),r=('r','sum')); print('trades',len(tr),'won %.2f'%(tr.r>-.0).mean(),'mean %.2f%% worst %.2f%% longest %d days'%(100*tr.r.mean(),100*tr.r.min(),tr.n.max()),'without best 3: %.2f%%'%(100*tr.r.sort_values()[:-3].mean()))
for a in('gold','btc'):
    X=pd.read_csv(f'/home/user/mint/research/bottle2/base_{a}.csv',index_col=0,parse_dates=True); X.index=X.index.astype('datetime64[ns]'); y=r.shift(-1); y.index=y.index.astype('datetime64[ns]'); j=X.join(y.rename('s'),how='inner').dropna(); print('link with E1',a,round(j.s.corr(j.e1),2),{k:'%+.1f a year on %d days (E1 %+.1f)'%(25200*j.s[j[k]].mean(),j[k].sum(),25200*(j.e1-j.tb)[j[k]].mean()) for k in('sideways','false','rally_decline')})
# holder form: MINT's gold is the token. hold token normally; swap to GLD when token dear (>.5%), back at the middle; or hold GLD and move into token when cheap
for nm,sd in(('gold holder: fund, token when cheap','buy'),('gold holder: token, fund when dear','sell')): rep(nm+' gain over staying',run('17h',.005,sd)[0]+run('17h',.005,sd)[1].abs()*.003/252)
r.to_csv('out_s2_daily.csv')
