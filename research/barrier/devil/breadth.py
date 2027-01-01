"""Breadth arithmetic for problems 5 and 6, and what the two-market design can and cannot give."""
import sys; sys.dont_write_bytecode=True
from math import sqrt,erf
import numpy as np
print('ratio of a book of N bets of equal reward s and mutual link r: s*sqrt(N/(1+(N-1)r))')
for s in(.2,.3,.5,.6):
    print('  s',s,{(N,r):round(s*sqrt(N/(1+(N-1)*r)),2) for N in(1,2,4,8,16,50) for r in(0,.1,.3)})
print('now: two bets giving .85 together, unlinked: each about',round(.85/sqrt(2),2))
print('a third unlinked market of TREND with reward s: new ratio'); 
for s in(.1,.18,.3,.6): print('   s %.2f -> %.2f'%(s,sqrt(.85**2+s*s)))
print('needed for mark 5 (ratio about .90 to .91) and mark 6 (about .90): extra unlinked reward',round(sqrt(.905**2-.85**2),2),'; for 1% typical fall and 30% a year see round4: 8')
print('\nA priced disaster: income reward q at swing v, that also loses k yearly swings of its own once in Y years together with MINT: net reward = q - k/Y')
for q in(.5,.8,1.):
    for k,Y in((2,5),(3,5),(3,10),(5,10)): print(f'   q {q} k {k} Y {Y}: {q-k/Y:.2f}',end=';')
    print()
print('\nHit rate needed to add 1 point a year to the gold or Bitcoin half by timing, for bets of h days, from link=2*reward... r = s/sqrt(bets a year)')
for h in(1/24,1,5,20): print('   bet length %.2f days: link needed for reward .37: %.4f'%(h,.37/sqrt(365/h)),'| move per bet in Bitcoin bp at 3.2%% a day: %.0f, gross per bet %.1f bp'%(320*sqrt(h),320*sqrt(h)*.37/sqrt(365/h)))
