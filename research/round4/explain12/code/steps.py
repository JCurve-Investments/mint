"""Every step from the past record to 12%, in the order it is explained. Inputs from plan/out/middle_inputs.json."""
import json,numpy as np
VB,VG,REST,V=13.2,5.0,1.45,14.5
def ret(b,g): return 100*np.expm1((REST+b*VB+g*VG-V*V/200)/100)
def join(m0,v0,x,v): w=v0/(v0+v); return m0+w*(x-m0),(v0*v/(v0+v))**.5,w
C,ce=.39,.28; r,rs=1.66,.38; d=.27; g0,g0s=.13,(.10**2+.2**2)**.5; gr,grs=.58,.19
v0=ce**2+.25**2; S=[]; add=lambda n,b,g:S.append(dict(step=n,btc=round(b,3),gold=round(g,3),ret=round(ret(b,g),2)))
add('record at its word',r,gr)
add('less .27 for choosing among about 50 tries (Bitcoin)',r-d,gr)
b1=join(C,v0,r-d,rs**2); add(f'join with 343 coins, record at full weight {b1[2]:.2f}',b1[0],gr)
b2=join(C,v0,r-d,2*rs**2); add(f'record at half weight {b2[2]:.2f}',b2[0],gr)
g1=join(g0,g0s**2,gr,grs**2); add(f'gold joined with 22 other funds, weight {g1[2]:.2f}',b2[0],g1[0])
g2=join(g0,g0s**2,gr,2*grs**2); add(f'gold record at half weight {g2[2]:.2f}',b2[0],g2[0])
print('parts of the last line, points a year: rest %.2f, bitcoin %.2f, gold %.2f, swing cost %.2f, log growth %.2f'%(REST,b2[0]*VB,g2[0]*VG,-V*V/200,REST+b2[0]*VB+g2[0]*VG-V*V/200))
sd=ret(b2[0],g2[0]); print('error of the level: %.2f (%.2f) bitcoin, %.2f (%.2f) gold; spread %.1f'%(b2[0],b2[1],g2[0],g2[1],((b2[1]*VB)**2+(g2[1]*VG)**2)**.5*1.12))
for m in(14,12): print('Bitcoin Sharpe implied by',m,round((100*np.log1p(m/100)-REST+V*V/200-g2[0]*VG)/VB,3))
# one changed judgement at a time
A=[]
def one(n,off=d,t=.25,wt=2,gwt=2): b=join(C,ce**2+t*t,r-off,wt*rs**2)[0]; g=join(g0,g0s**2,gr,gwt*grs**2)[0]; A.append((n,round(ret(b,g),2)))
one('as used'); one('no deduction for choice',off=0); one('no half weight (both halves)',wt=1,gwt=1); one('neither',off=0,wt=1,gwt=1); one('Bitcoin may differ by .33 (reviewer)',t=.33); one('by .5',t=.5); one('by .15',t=.15)
for s in S: print(s)
for a in A: print(a)
json.dump(dict(steps=S,one=A),open('/home/user/mint/research/round4/explain12/out/steps.json','w'),indent=1)
