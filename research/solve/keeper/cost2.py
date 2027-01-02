"""Step 1, second look: the tracking gap without the launch weeks, the one large price gap, weekend gaps held, fund fee rise. Run from /tmp after cost.py"""
import io,contextlib
import sys; sys.path.insert(0,'/home/user/mint/research/solve/keeper')
with contextlib.redirect_stdout(io.StringIO()): from cost import *
c0=(q/chk-1).abs(); print('price gaps over 1%:',(c0>.01).sum(),'of',len(c0),c0.nlargest(4).to_dict())
Z=np.log(X.div(X.spot,axis=0)); Z=Z-Z.iloc[-1]; print('premium path, %, first days and quarter middles'); print((100*Z.head(6)).round(2).to_string()); print((100*Z.resample('QE').median()).round(2).to_string())
for a in('2024-02-01','2024-07-25','2025-01-02'):
    Y=Z[a:]; tt=(Y.index-Y.index[0]).days/365.25; print(a,{k:f'slope {100*np.polyfit(tt,Y[k],1)[0]:+.2f}% a year' for k in('IBIT','FBTC','BITB')})
    hh=h.reindex(X.index); fr=.5*X.IBIT.pct_change()+.5*X.FBTC.pct_change(); z=(.5*hh.shift(1)*(fr-(X.spot.pct_change()-.0025*days/365)))[a:].dropna(); print('   fund less model, points of account a year %+.3f (%.3f)'%(100*z.mean()*252,100*z.std()/len(z)**.5*252))
    z=(.5*hh.shift(2)*(fr-(X.spot.pct_change()-.0025*days/365)))[a:].dropna()
print('fund fee, points of account: .25%%: %.3f, 1%%: %.3f'%(.5*.25*F[1].mean(),.5*1.*F[1].mean()))
