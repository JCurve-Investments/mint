"""data check: local gold funds against world gold in local money at the local closing minute. No later returns."""
import sys; sys.path.insert(0,'/home/user/mint/research/doors/facts'); from lib import *
X=hd('xauusd')
def fx(c,ix,hm,tz,off):
    if c=='USD': return 0.
    m={'JPY':('usdjpy',1),'AUD':('audusd',-1),'EUR':('eurusd',-1),'ZAR':('usdzar',1),'HKD':('usdhkd',1)}
    if c in m: d=FX.setdefault(c,hd(m[c][0])); return m[c][1]*np.log(at(d,ix,hm,tz,off=off,tol=30))
    y=Y(c+'=X').close; i=y.index.union(ix); return ((np.log(y).reindex(i).ffill(limit=5)+np.log(y.shift(1)).reindex(i).ffill(limit=5))/2).reindex(ix)   # Yahoo's daily rate closes at night in London: middle of this and the day before
FX={}
T=[('1540.T','JPY','15:00','Asia/Tokyo'),('1326.T','JPY','15:00','Asia/Tokyo'),('518880.SS','CNY','15:00','Asia/Shanghai'),('GOLDBEES.NS','INR','15:30','Asia/Kolkata'),('4GLD.DE','EUR','17:30','Europe/Berlin'),('SGLN.L','GBP','16:30','Europe/London'),('GOLD.AX','AUD','16:00','Australia/Sydney'),('GLD.JO','ZAR','17:00','Africa/Johannesburg'),('2840.HK','HKD','16:00','Asia/Hong_Kong'),('411060.KS','KRW','15:30','Asia/Seoul')]
def hours(f,ix,hm):
    h=np.array([hm]*len(ix),dtype=object)
    if f.endswith('.T'): h[ix>='2024-11-05']='15:30'
    return list(h)
def prem(f,c,hm,tz,off=0):
    y=Y(f); ix=y.index; h=hours(f,ix,hm)
    g=np.log(at(X,ix,h,tz,off=off,tol=30)); e=fx(c if c!='GBP' else 'USD',ix,h,tz,off)
    if c=='GBP': e=-np.log(at(FX.setdefault('GBP',hd('gbpusd')),ix,h,tz,off=off,tol=30))
    return np.log(y.close)-g-e
if __name__=='__main__':
    for f,c,hm,tz in T:
        o={}
        for off in(-60,-15,-5,0,5,10,15,60):
            p=prem(f,c,hm,tz,off); e=p.diff(); o[off]=1e4*(e.dropna()-e.median()).abs().groupby(e.dropna().index.year).median()
        o=pd.DataFrame(o); p=prem(f,c,hm,tz); d=p-p.rolling(250,min_periods=120).median(); print(f,'bp by year, best offset',o.idxmin(axis=1).to_dict(),'\n  at 0:',o[0].round(0).to_dict(),'\n  swing of premium around its year middle, %:',(100*d).groupby(d.index.year).std().round(2).to_dict(),'biggest',(100*d).abs().max().round(1),d.abs().idxmax().date(),'zero-volume days',round((Y(f).vol.fillna(0)==0).mean(),2))
