"""re-run ten-year bank with E1 only, keep daily returns and truth; own guard code; two ways of averaging. Diagnosis only."""
import sys,os; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/exam5'); import exam5long as X5
sys.path.insert(0,'/home/user/mint/research/institute'); from rules5 import *; import pickle
O=[]
for w in X5.WORLDS:
    for h in range(60):
        M,x=X5.make_long(w,h); x=dict(x); t=x.pop('truth'); r=acc5(M,x,{},{})[0][S0:]; O.append((w,h,r-M.ir[S0:],M.ir[S0:],np.asarray(t['strength'])[S0:],t['change']))
pickle.dump(O,open('/tmp/review_long.pkl','wb'))
