"""F1 to F4 and the shown groups. python3 -I prem.py"""
import sys,pickle; sys.path.insert(0,'/home/user/mint/research/doors/facts'); from lib import *; import clock2
def fix(p):
    d=p.dropna(); j=d.diff(); k=j.where(j.abs()>.25,0.).fillna(0).cumsum(); return (d-k).reindex(p.index)
def accr(y):
    """share of the next payout already inside the price: last paid amount x days since / usual gap"""
    e=y['div'][y['div']>0]; 
    if len(e)<3: return pd.Series(0.,y.index)
    last=e.reindex(y.index).ffill().shift(0); dt=pd.Series(y.index.where(y['div']>0),y.index).ffill(); days=(y.index-pd.DatetimeIndex(dt)).days.values.astype(float); gap=pd.Series(e.index).diff().dt.days.median(); on=days<2.2*gap
    return pd.Series(np.where(on,np.minimum(days/gap,1.5)*last.values,0.),y.index).fillna(0)
NY='America/New_York'
def spot(f,s,g=1):
    y=Y(f); return fix(np.log(y.close-accr(y))-g*np.log(at(hd(s),y.index,'16:00',NY)))
C={}; T={}   # clue, target price
def put(n,p,t,med=250): C[n]=clue(p,med); T[n]=t
S=lambda f:Y(f).adj
for f,s,g in(('SLV','xagusd',1),('SIVR','xagusd',1),('GLD','xauusd',1),('IAU','xauusd',1),('SGOL','xauusd',1)): put(f,spot(f,s,g),S('SLV' if f=='SIVR' else 'GLD' if f in('IAU','SGOL') else f))
for f,s,g in(('FXE','eurusd',1),('FXB','gbpusd',1),('FXY','usdjpy',-1),('FXA','audusd',1),('FXC','usdcad',-1),('FXF','usdchf',-1)): put(f,spot(f,s,g),S(f))
g,s,pl,pa=[Y(k).close for k in('GLD','SLV','PPLT','PALL')]; ix=g.index
def tr(f,m,t,nm=None): y=Y(f); put(nm or f,fix(np.log(y.close)-np.log(m.reindex(y.index))),t)
# one GLD share held about a tenth of an ounce, SLV about one: 1 oz gold + 45.4 oz silver
oz=g*10+s*45.4; lr=lambda a:np.log(a)
tr('PHYS',g,g); tr('PSLV',s,s); tr('CEF',oz,oz); mix=np.exp((lr(pl)+lr(pa))/2); tr('SPPP',mix,mix)
# shown
gt=np.exp(.0+lr(g*.3+s*1.1+pl*.04+pa*.06)); 
L=[('1540.T','JPY','15:00','Asia/Tokyo'),('518880.SS','CNY','15:00','Asia/Shanghai'),('4GLD.DE','EUR','17:35','Europe/Berlin'),('PHAU.L','USD','16:30','Europe/London'),('GOLD.AX','AUD','16:10','Australia/Sydney'),('2840.HK','HKD','16:00','Asia/Hong_Kong'),('GOLDBEES.NS','INR','15:30','Asia/Kolkata'),('1326.T','JPY','15:00','Asia/Tokyo')]
Z={}; P={}
for f,c,hm,tz in L: P[f]=fix(clock2.prem(f,c,hm,tz)); Z[f]=clue(P[f])
al=pd.DataFrame({f:Z[f].reindex(Z[f].index.union(ix)).ffill(limit=4).reindex(ix) for f in Z})   # local day t closes before New York's day t
six=['1540.T','518880.SS','4GLD.DE','PHAU.L','GOLD.AX','2840.HK']; comp=al[six].mean(axis=1).where(al[six].notna().sum(axis=1)>=3); C['LOCAL']=comp; T['LOCAL']=S('GLD')
for f in Z: C['loc '+f]=al[f]; T['loc '+f]=S('GLD')
clock2.X=hd('xagusd')
for f,c,hm,tz in(('1542.T','JPY','15:00','Asia/Tokyo'),('PHAG.L','USD','16:30','Europe/London'),('ETPMAG.AX','AUD','16:10','Australia/Sydney')): q=clue(fix(clock2.prem(f,c,hm,tz))); C['locS '+f]=q.reindex(q.index.union(ix)).ffill(limit=4).reindex(ix); T['locS '+f]=S('SLV')
if __name__=='__main__':
    pickle.dump((C,T,{k:v for k,v in P.items()}),open('/tmp/facts/prem.pkl','wb'))
    def show(nm,K,cols=('m1','m5','m20')):
        F=lambda lag=1,a=None,b=None,h=5: [frame(C[k],T[k],h,lag,a,b,dict(m1=lr(T[k]).diff(),m5=lr(T[k]).diff(5).shift(1),m20=lr(T[k]).diff(20).shift(6))) for k in K]
        m,e,q=panel(F()); m2,e2,_=panel(F(2),n=300); mn,en,_=panel(F(),cols,n=300); m0,e0,_=panel(F(0,h=1),n=300); h1=panel(F(1,None,'2016-12-31'),n=300); h2=panel(F(1,'2017-01-01'),n=300); h20=panel(F(1,h=20),n=300,months=3)
        print(f'{nm:10s} {m:+.3f} ({e:.3f}) | day later {m2:+.3f} ({e2:.3f}) | net of past moves {mn:+.3f} ({en:.3f}) | to 2016 {h1[0]:+.3f} ({h1[1]:.3f}) 2017 on {h2[0]:+.3f} ({h2[1]:.3f}) | next 20d {h20[0]:+.3f} ({h20[1]:.3f}) | impossible next day {m0:+.3f} ({e0:.3f}) | each',dict(zip(K,q.round(3))),'n',[len(x) for x in F()],flush=True)
    G=sys.argv[1:] or ['main']
    if 'main' in G:
        show('F1 silver',['SLV']); show('F2 money',['FXE','FXB','FXY','FXA','FXC','FXF']); show('F3 trusts',['PHYS','PSLV','CEF','SPPP']); show('F4 local',['LOCAL'])
    if 'shown' in G:
        for k in('GLD','IAU','SGOL','SIVR'): show(k,[k])
        for k in Z: show(k,['loc '+k])
        show('silver loc',[k for k in C if k.startswith('locS')])
