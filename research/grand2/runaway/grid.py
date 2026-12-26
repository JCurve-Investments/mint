from eng import *
import time
pd.set_option('display.width',250,'display.max_rows',500,'display.max_columns',40)
if __name__=='__main__':
    X=[Data('design'),Data('late')]; print([len(x.sa) for x in X], [float(np.mean(x.A['py']%1!=0)) for x in X]); R=[]
    for D,sh in [(d,False) for d in(1,2,3,5,7,10,15,20,30,50)]+[(.25,True),(.5,True),(.75,True)]:
        t0=time.time(); f=pd.concat([x.fills(D,sh) for x in X],ignore_index=True)
        for c in('event','cat','series','ticker'): f[c]=f[c].astype(str).astype('category')
        f.to_parquet(S+f'f_{D}.parquet'); r=table(f,'per',cols=('g','gt','gm','gh','mtm')); r.insert(0,'d',D); R.append(r); print(D,round(time.time()-t0)); print(r.round(2).to_string(index=False),flush=True)
    pd.concat(R).to_csv(H+'/out/grid_all.csv',index=False,float_format='%.3f')
