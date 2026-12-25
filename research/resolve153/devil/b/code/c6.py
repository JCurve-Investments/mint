"""C6: how often does the procedure bury or promote made-up ideas? True reward for risk (after costs) 0, .1, .2, .3, -.2 for Bitcoin/gold. Ten years of own history (error 1/sqrt(10)); other markets differ from it by a real spread of .15 and are measured with error .10 or .20. Seeds 8,520,001 up.
Class 2: gain>0, still >=0 at doubled costs (costs take .1 of reward for risk more), chance >=.8 with the study's prior (Student-t 5, middle -.15, spread .25), new evidence of the same sign.
Class 4: a) own 90% upper end <=0 in the original use AND the translation (two results on the same years, linked .5); b) edge before costs: pooled 90% upper end below the cost, own number within two errors; c) (comparisons) upper end <=0."""
import numpy as np
from scipy import stats as st
X=np.linspace(-5,5,1001);P=st.t.pdf((X+.15)/.25,5);P/=P.sum();N=20000
def chance(x,s):L=np.exp(-.5*((x[:,None]-X)/s[:,None])**2)*P;return L[:,X>0].sum(1)/L.sum(1)
seed=8520001;print('true | own history only: class2 4a | with new markets (error .10): class2, 4a, 4b, 4b if spread ignored, 4 any | (error .20) class2, 4 any | version comparison linked .9: 4c')
for true in (-.2,0.,.1,.2,.3):
    g=np.random.default_rng(seed);seed+=1;sd=10**-.5;z=g.standard_normal((N,6));own=true+sd*z[:,0];orig=true+sd*(.5*z[:,0]+.75**.5*z[:,1]);cost=.1;hi=lambda x,s:x+1.645*s;f=lambda q:f'{100*q.mean():4.1f}%'
    c2=(own>0)&(own-cost>=0)&(chance(own,np.full(N,sd))>=.8);a=(hi(own,sd)<=0)&(hi(orig,sd)<=0);R=[f(c2),f(a)]
    for en in (.1,.2):
        new=true+.15*z[:,2]+en*z[:,3];sn=np.hypot(en,.15);w=np.array([sd**-2,sn**-2]);s=w.sum()**-.5;m=(w[0]*own+w[1]*new)/w.sum();cc=(m>0)&(own>0)&(own-cost>=0)&(new>0)&(chance(m,np.full(N,s))>=.8);ok=np.abs(own-new)<2*np.hypot(sd,en);b=(hi(m,s)<0)&ok;w0=np.array([sd**-2,en**-2]);s0=w0.sum()**-.5;m0=(w0[0]*own+w0[1]*new)/w0.sum();b0=(hi(m0,s0)<0)&ok;R+=[f(cc),f(a),f(b),f(b0),f(a|b)] if en==.1 else [f(cc),f(a|b)]
    d=true+(2*(1-.9)/10)**.5*z[:,4];R.append(f(d+1.645*(2*(1-.9)/10)**.5<=0));print(f'{true:+.1f} |',' '.join(R))
# a whole family of 153 useless ideas that share luck: how many class 2s come out, and how many truly useful (.2) ideas among them if one in ten is
g=np.random.default_rng(8520100);C=[]
for _ in range(400):
    t=np.where(g.random(153)<.1,.2,g.choice([0.,-.2,-.5],153));o=t+10**-.5*(.5*g.standard_normal()+.75**.5*g.standard_normal(153));n=t+.15*g.standard_normal(153)+.15*g.standard_normal(153);sn=np.hypot(.15,.15);w=np.array([10,sn**-2]);m=(10*o+w[1]*n)/w.sum();s=w.sum()**-.5;c=(o>.1)&(n>0)&(chance(m,np.full(153,s))>=.8);C.append((c.sum(),(c&(t>0)).sum(),(m+1.645*s<0).sum(),((m+1.645*s<0)&(t>0)).sum(),(t>0).sum()))
print('153 ideas, a tenth truly +.2, the rest 0, -.2 or -.5: class 2, of them true; class 4, of them true gains; true gains in all:',np.mean(C,0).round(1))
