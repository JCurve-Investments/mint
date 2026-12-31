import sys,io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from s2b import *
lo=np.log(px('GLD').open.reindex(G.index)/oz.reindex(G.index)); lg=np.log(G); T={k:np.log(at(P,G.index,k,0)) for k in('10h','16h','17h','20h','23h')}
for a,b in(('2020-08','2023-12'),('2024-01','2025-06')):
    def sl(y): q=pd.concat([x,y],axis=1).dropna()[a:b]; b_=np.polyfit(q.iloc[:,0],q.iloc[:,1],1)[0]; e=q.iloc[:,1]-b_*q.iloc[:,0]; return '%+.2f (%.2f)'%(b_,e.std()/q.iloc[:,0].std()/len(q)**.5)
    print(a,'per 1% gap the token moves 16-17h',sl(T['17h']-T['16h']),'17-23h',sl(T['23h']-T['17h']),'23h to next 10h',sl(T['10h'].shift(-1)-T['23h']),'10-16h',sl(T['16h'].shift(-1)-T['10h'].shift(-1)),'| GLD 16h to open',sl(lo.shift(-1)-lg),'open to close',sl(lg.shift(-1)-lo.shift(-1)))
w=st(); wp=w.shift(1).fillna(0); a17=np.exp(T['17h']); rt=a17.pct_change(); 
# gold leg entered/left at the NEXT open: position in gold over day i-1 open(i)->open(i+1)
og=np.exp(lo); rgo=og.shift(-1)/og-1; tot=wp*rt-wp*(og/og.shift(1)-1).shift(-1)*1.0
rep('token 17h, gold leg only at next open',tot-(w-wp).abs()*.0012-wp.abs()*.003/252)
gc=px('GCF').close.reindex(G.index).ffill()
# signal seen from GOLD at 16:00 but token gap measured with 15:00 token price (a slower eye)
