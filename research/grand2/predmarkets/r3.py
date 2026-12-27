"""R3: a bid for the long shot rests at L cents in every traded contract, from its first trade on, one fill a contract and side.
strict: filled when a taker pays more than 100-L for the favourite (we pay L); size = half of what traded above, in that first minute."""
import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
from sim import *
def ruleR3(t,L):
    x=t.sort_values('ts',kind='stable'); ft=x.drop_duplicates('ticker')[['ticker','ts']].rename(columns={'ts':'t0'})
    z=x[x.c>100-L]; f=z.drop_duplicates(['ticker','yes']).copy(); f=f.merge(ft,on='ticker',how='left'); f=f[f.ts>f.t0+pd.Timedelta('1min')]   # resting after the first trade
    k=z.merge(f[['ticker','yes','ts']].rename(columns={'ts':'t1'}),on=['ticker','yes']); k=k[k.ts<k.t1+pd.Timedelta('1min')]; s=k.groupby(['ticker','yes'],observed=True).n.sum().rename('nn').reset_index(); f=f.merge(s,on=['ticker','yes'],how='left')
    f['size']=.5*f.nn; f['q']=float(L); f['stake']=f.q; f['g']=100*(~f.win)-f.q; f['ticker']=f.ticker.astype(str); return f
if __name__=='__main__':
    which=sys.argv[1]; t=cached(which); R=[]
    for L in(1,2,3,4,5,7,10):
        f=ruleR3(t,L); n=f.g-mfee(f.q,f.ts)
        for lab,k in [('all',f.q>0),('<24h',f.hrs<=24),('>24h',f.hrs>24)]+([(c,f['cat']==c) for c in('Financials','Climate and Weather','Economics','Politics','Crypto','Sports','Health','Entertainment')] if L in(2,4) else []):
            v=f[k]
            if len(v)<100: continue
            s=stat(n[k],v.stake,v.day,v.event); d=n[k].groupby(v.day).sum().sort_values(ascending=False); w=np.minimum(v['size'],1000); mw,sw,_=cl(n[k],w,v.day)
            R.append(dict(L=L,part=lab,**{a:s[a] for a in('bets','days','events')},won=100*(~v.win).mean(),net_c=(n[k]).mean(),se_c=s['se']*L/100,less5=d.iloc[5:].sum()/len(v),sizew_c=mw,se_w=sw,med=v['size'].median(),usd_profit=(n[k]*w).sum()/100))
    R=pd.DataFrame(R);pd.set_option('display.width',220);print(R.round(2).to_string(index=False)); R.to_csv(__file__.rsplit('/',1)[0]+f'/out/r3_{which}.csv',index=False,float_format='%.3f')
    f=ruleR3(t,4); print(f.groupby(f.close.dt.year).agg(n=('g','size'),net=('g','mean')).round(2).to_string()); m=(f.ts-f.t0).dt.total_seconds()/3600
