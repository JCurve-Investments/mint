"""Second grid: reference price, refresh, look-back, time to close, distance."""
from eng import *
pd.set_option('display.width',250,'display.max_rows',500,'display.max_columns',40)
X=[Data('design'),Data('late')];R=[]
for step,mn,look in((3600,False,24),(3600,True,24),(3600,True,168),(600,True,24),(60,True,24)):
    for D,sh in((10,False),(15,False),(20,False),(30,False),(40,False),(50,False),(.33,True),(.5,True),(.67,True)):
        f=pd.concat([x.fills(D,sh,step=step,mn=mn,look=look) for x in X],ignore_index=True); f=f[f['cat'].astype(str)!='Financials'] 
        for c in('event','cat','series','ticker'): f[c]=f[c].astype(str).astype('category')
        if step==3600 and mn: f.to_parquet(S+f'm_{D}_{look}.parquet')
        for lab,v in (('all',f),('>12h',f[f.hrs>12]),('<12h',f[f.hrs<=12])):
            r=table(v,'per'); r.insert(0,'part',lab);r.insert(0,'d',D);r.insert(0,'look',look);r.insert(0,'mn',mn);r.insert(0,'step',step);R.append(r)
R=pd.concat(R);R.to_csv(H+'/out/grid2.csv',index=False,float_format='%.3f')
P=R.pivot_table(index=['part','step','mn','look','d'],columns='per',values=['n','g','g_se','g_w','g_wse','usds'],sort=False).swaplevel(axis=1).sort_index(axis=1,level=0,sort_remaining=False); print(P.round(1).to_string())
