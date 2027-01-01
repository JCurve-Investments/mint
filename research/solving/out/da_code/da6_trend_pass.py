"""Quant report solution 3: is the pass mark (combined estimate above 0.2) already met before the test?"""
from statistics import NormalDist as N
w0=1/.28**2;w1=1/.20**2;m=(.11*w0+.30*w1)/(w0+w1);print('combined before any new data %.3f'%m)
for se in(.28,.35,.45):
    need=(.2*(w0+w1+1/se**2)-(.11*w0+.30*w1))*se**2
    print('new-data error',se,'needed new result %.2f'%need,'chance to pass if truth is 0: %.2f; if truth .3: %.2f'%(1-N(0,se).cdf(need),1-N(.3,se).cdf(need)))
print('unlocks: smallest visible for n independent events, 20% spread',{n:round(2.8*20/n**.5,1) for n in(50,150,300,800)})
print('paired orders for a saving s with spread .10:',{s:round((2.8*.1/s)**2) for s in(.01,.02,.03)})
