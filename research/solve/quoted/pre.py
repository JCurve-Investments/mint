"""Seen Bitcoin only: how flat is the ground round 10%? For the power line of the plan."""
import sys; sys.path.insert(0,'/home/user/mint/research/solve/quoted'); from lib import *
B,V=panel('bn','BTC',start='2020-07-01'); p=front(B)
r0,a,l=both(p,'bn')
for e in(.03,.04,.06,.08,.10,.12,.15,.20): r,_,_=both(p,'bn',enter=e); print(e,'excess %.2f'%err(r.x)[0],'less always %.2f (%.2f)'%err(r.x-a.x),'less 10%% %.2f (%.2f)'%err(r.x-r0.x))
