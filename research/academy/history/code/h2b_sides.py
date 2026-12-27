import sys; sys.path.insert(0,'/home/user/mint/research/academy/history/code'); src=open('/home/user/mint/research/academy/history/code/h2.py').read().split("    RD=run(")[0].replace("RE=run(Xe.values,P,P,wgt,e,names,perm,'entry')","pass"); sys.argv=['x','6']; exec(src)
o=[]
for nm,X_,Y,ent in (('entry',Xe,P,True),('during',X2,P2,False)):
    for c_ in X_:
        x=X_[c_].values; ok=x==x; lo,hi=np.quantile(x[ok],[1/3,2/3]); a=[Y[ok&(x<=lo)].mean(),Y[ok&(x>lo)&(x<hi)].mean(),Y[ok&(x>=hi)].mean()]; print(nm,c_,np.round(a,3),'border',round(lo,3),round(hi,3)); 
        if (ent and c_ in('swing_change','previous_result','since_30d_low')) or (not ent and c_ in('move_90d','gold_trend')): o.append((c_,1 if a[2]<a[0] else -1,ent))
json.dump(o,open('/home/user/mint/research/academy/history/out/sides.json','w')); print(o)
x=X2.gold_trend.values; f=np.nan_to_num(x)<=np.nanquantile(x,1/3)
for hi_ in (0,1): 
    f=(x>=np.nanquantile(x,2/3)) if hi_ else (x<=np.nanquantile(x,1/3)); print('gold third',hi_,[ (round(P2[(e2==a)&f].mean(),3),round(P2[(e2==a)&~f].mean(),3),int(((e2==a)&f).sum())) for a in range(5)],'runs',len(spells(f)))
