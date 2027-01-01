"""Long daily table 1928 - June 2025: S price, r share total return, tb T-bill for the day, b bond return (monthly years: on last session of month)."""
import json,numpy as np,pandas as pd
R='/tmp/third_raw/'; Z='2025-06-30'
def fred(f):
    d=pd.read_csv(R+f'f_{f}.csv',index_col=0,parse_dates=True).iloc[:,0]; return pd.to_numeric(d,errors='coerce').dropna()[:Z]
def yah(f,col='close'):
    r=json.load(open(R+f'y_{f}.json'))['chart']['result'][0]; i=pd.to_datetime(r['timestamp'],unit='s').normalize()
    v=r['indicators']['quote'][0]['close'] if col=='close' else r['indicators']['adjclose'][0]['adjclose']; return pd.Series(v,i,dtype=float).dropna()[:Z]
def shiller(): return pd.read_csv(R+'shiller.csv',index_col=0,parse_dates=True)[:Z]
def bondret(y,mat,dt):
    """y yield (fraction) series; par bond bought at the previous yield, priced at the new one after dt years"""
    y0=y.shift(1); v=(1+y/2)**(-2*(mat-dt)); return y0/y*(1-v)+v-1+(1+y0/2)**(2*dt)-1
def table():
    s=yah('%5EGSPC'); i=s.index; sh=shiller(); gap=pd.Series(i,i).diff().dt.days.fillna(1)
    dv=sh.Dividend.replace(0,np.nan).ffill().shift(1).reindex(i,method='ffill')        # dividend known a month earlier
    r=s.pct_change()+dv/s.shift(1)*gap/365
    a=fred('M1329AUSM193NNBR')[:'1933-12'];b=fred('TB3MS')['1934':'1953-12']; m=pd.concat([a,b]).shift(1); d=fred('DTB3')['1954':]
    tb=pd.concat([m[:'1953-12'],d]).reindex(i,method='ffill').shift(1).bfill()/100*gap/365
    lt=pd.concat([fred('LTGOVTBD')[:'1953-03']]); g=fred('GS10')[:'1961-12']; me=pd.Series(i,i).groupby([i.year,i.month]).last(); me=pd.DatetimeIndex(me.values)
    B=pd.Series(np.nan,i); 
    for y,mat in((lt,15),(g,10)):
        x=bondret(y/100,mat,1/12).dropna(); x.index=x.index.to_period('M'); q=pd.Series(me,me.to_period('M')); q=q[q.index.isin(x.index)]; B[pd.DatetimeIndex(q.values)]=x[q.index].values
    d10=(fred('DGS10')/100).reindex(i[i>='1962']).ffill(); k=bondret(d10,10,1/252.); B[k.index[1:]]=k.values[1:]
    return pd.DataFrame(dict(S=s,r=r,tb=tb,b=B.fillna(0.),gap=gap))
if __name__=='__main__':
    # CHECKS of the data only (no reward printed)
    y=pd.Series([.05,.05,.06]); print('bond check: unchanged 5%% 1y = %.4f (want .0506), up 1 point %.4f (about -.068+.05)'%tuple(bondret(y,10,1.).values[1:]))
    t=table(); print(t.iloc[[0,1,2,-1]]); print(t.isna().sum().to_dict()); print('T-bill by decade',(t.tb.groupby(t.index.year//10*10).sum()*10).round(1).to_dict())
    c=yah('IEF','adj').pct_change(); j=c.index.intersection(t.index); print('bond return link with IEF',round(c[j].corr(t.b[j]),3),'swing ratio',round(t.b[j].std()/c[j].std(),2)); c=yah('SPY','adj').pct_change(); j=c.index.intersection(t.index); print('share link with SPY',round(c[j].corr(t.r[j]),3),'yearly gap of means, points',round(25200*(t.r[j]-c[j]).mean(),2))
