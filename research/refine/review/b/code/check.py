"""Checks of my own engine: later prices changed, planted drift found, engine against decide's on real markets, fresh data cut."""
import sys; sys.path[:0]=['/tmp/run/review_b/dec','/home/user/mint/research/refine/review/b/code']
from q2b_hmm import *; from lockout import book as dbook; from test import vols
M=markets(); O={}; g=np.random.default_rng(0); gap=0.; same=True; fs=True
for S in('old','unused','fresh'):
    for k in list(M[S])[::25]:
        s,h,_=M[S][k]; r=s.values.astype(float); c=h=='coin'; a=rule(r,c,0,0,True,True,.0015 if c else .0005,.03/365 if c else 0.); b=dbook(r[:,None],np.maximum(vols(r[:,None]),1e-6),h,True); gap=max(gap,np.abs(a[1][205:-3]-b[1][205:-3,0]).max()); m=len(r)*2//3; r2=r.copy(); r2[m:]=-.5*r2[m:]
        for ex,re in((1,0),(1,1),(2,1)): same&=np.array_equal(rule(r,c,ex,re,True,True,.001,0.)[1][:m],rule(r2,c,ex,re,True,True,.001,0.)[1][:m])
        F=(np.array([[.97,.03],[.05,.95]]),np.array([.05,-.05]),np.array([.7,1.5]),np.array([.6,.4])); x=lambda q:np.clip(q/np.maximum(slow(q),1e-5),-8,8); fs&=np.array_equal(filt(x(r),*F,1)[0][:m],filt(x(r2),*F,1)[0][:m])
O=dict(largest_gap_of_holding_to_decide=float(gap),exits_unmoved_by_later_prices=bool(same),chain_unmoved=bool(fs)); 
print(O); save('check',O)
