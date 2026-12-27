"""The one look at the hidden bank: python3 -B hidden_run.py <histories> <part> <parts>"""
from run import *; sys.path.insert(0,'/home/user/hidden_bank'); import lab,bank
W=bank.WORLDS; n,p,k=map(int,sys.argv[1:4]); O=[]
fam=lambda w:(W[w]['family'] if isinstance(W[w],dict) else W[w][0]) if isinstance(W,dict) else bank.INFO[w]['family'] if hasattr(bank,'INFO') else 'all'
if __name__=='__main__':
    for w in list(W)[p::k]: O+=[dict(family=fam(w),world=w,gen=0)|q for q in world(lambda w,g,h:bank.make(w,h),w,0,n,'hidden')]
    pd.DataFrame(O).to_csv(f'/tmp/w/raw_hidden_1_{p}.csv',index=False)
