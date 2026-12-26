"""Question 4, second cycle (after the first look): is there a link at all when nothing is fitted ahead? Slopes over all days, errors by 4 weeks; loss measured in swings and in plain percent. usage: q4b.py"""
import re
src=open('/home/user/mint/research/round4/info/code/q4.py').read();a=src.index("O['shares'],a0");b=src.index('# coins');c=src.index("O['coins'],c0")
exec(src[:a]);exec(src[b:c]);Q={}
for nm,x,B_,C_ in(('shares',A,B,CC),('coins',A2,B2,['rr','term'])):
    x=x.copy();yr=pd.to_datetime(x.d*86400,unit='s').dt.year.values
    for t in C_+(['vix'] if nm=='shares' else ['lev']):
        o=[k for k in B_+C_ if k!=t] if t in C_ else B_[:4]
        z=lambda k:((x[k]-x[k].mean())/x[k].std()).clip(-4,4).values
        r=cl(np.c_[z(t),np.c_[tuple(z(k) for k in o)]],x.big.values/x.big.mean(),x.d.values//28);Q[f'{nm}: {t}']=dict(relative_change_per_unit=r[0][0],err=r[1][0],t=r[2][0]);r=cl(np.c_[z(t),np.c_[tuple(z(k) for k in o)]],np.where(x.on,x.nxt/x.sdu,np.nan),x.d.values//28);Q[f'{nm}: {t}, pay next day']=dict(slope=r[0][0],err=r[1][0],t=r[2][0])
print(json.dumps(Q,indent=0,default=float));save('q4b.json',Q)
