"""which specialist earns in which condition: made-up worlds by generator level and by realised quarter; real quarters of Bitcoin, gold, 40 other futures and currencies"""
import sys,glob; from spec import *; import worlds as Wd,runw,cond,real
def load(a,b,keys=('Y','M','H','Q')):
    fs=[np.load(f) for f in sorted(glob.glob(f'/tmp/in/w_{a}_{b}_?.npz'))]; D={k:np.concatenate([f[k] for f in fs]) for k in keys}
    if 'X' in D and a=='btc': x=D['X']; x[:,1:,13]=x[:,:-1,13].copy()      # stored banks carry the same day's funding: move it one day
    return D
def seas(x): return x.std()/len(x)**.5
if __name__=='__main__':
    pd.set_option('display.width',260,'display.max_columns',40,'display.max_rows',300)
    for a in('btc','gold'):
        D=load(a,1); N=runw.SP(a); yr=YR[a]; Y=np.log1p(np.clip(D['Y'],-.95,None)); A=100*np.expm1(np.clip(Y.mean(1)*yr,-5,5)); sw=D['Y'].std(1)*yr**.5*100; med=pd.Series(100*Y.mean(1).mean(0)*yr,N); R=Wd.recipes(a,extra=220); dm=Wd.dims(a); O={}
        X=100*Y.mean(1)*yr          # log points a year
        for j,(d,l) in enumerate(dm.items()):
            lv=np.array([R[i][j] for i in D['M'][:,0]])
            for x,nm in enumerate(l): O[d,nm]=X[lv==x].mean(0)
        T=pd.DataFrame(O,index=N).T; T['best']=T[N].idxmax(1); print(a,'log points a year, all worlds equal'); print(pd.concat([pd.DataFrame([X.mean(0)],columns=N,index=[('all','')]),T]).round(1).to_string()); T.round(2).to_csv(f'out_matrix_{a}.csv')
