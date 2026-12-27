"""Close relatives of the fault, each checked by running."""
from test_repair import *
print('\n1. exchange failure at 05:00 (half lost, price flat): hour of the new short and of the refill, whatever the transfer time')
for dl in(24,197):
    M,I=jump(1.,days=40); L=new(M,I,ev=10*24+5,phi=.5,delay=dl); print('  delay',dl,'short by day 10..14 (share):',np.round(L[10:15,C['q']],3),'coins at exchange',np.round(L[10:15,C['cx']],3),'T-bills',np.round(L[10:15,C['T']],3))
print('2. exchange failure and jump two hours later: closings / end value (was, academy, repair, option)')
for dt in(-2,2,30):
    M,I=jump(2.6,days=40,at=10*24+5+dt); print('  jump',dt,'h after:',[(closed(f(M,I,ev=10*24+5,phi=.5)),round(f(M,I,ev=10*24+5,phi=.5)[-1,0],3)) for f in(old,academy,new,sell)])
print('3. account below zero goes on trading (jump to 5, back to the start after 3 hours)')
for f,nm in((old,'was'),(new,'repair'),(sell,'option')):
    M,I=jump(5.,back=(3,1.),days=60); L=f(M,I); print('  ',nm,'value by day 5,6,8,20,60:',np.round(L[[5,6,8,20,60],0],3),'coins',round(L[-1,5]+L[-1,6],3),'moves of orders',round(L[-1,C['turnb']],2))
print('4. the closing fee of 1% is not in the column cost')
M,I=jump(2.6,days=40); a=new(M,I); M2,I2=jump(2.4,days=40); b=new(M2,I2); print('   loss with one closing',round(1-a[-1,0],4),'cost column',round(a[-1,C['cost']],4),'| without',round(1-b[-1,0],4),round(b[-1,C['cost']],4))
print('5. cash that never comes: T-bills all gone (gold .85 twice as large would need credit); crash dollars and T-bills, size 1, after a rise to 6 times')
for J in(6.,10.): M,I=jump(J,wg=.85,days=60); print('  J',J,[(closed(f(M,I)),round(f(M,I)[-1,0],3),'net',round(float(f(M,I)[-1,5:8].sum()/f(M,I)[-1,0]),3)) for f in(old,academy,new,sell)])
print('6. too few coins: coins sold down by half (S=.05) and a refill range that cannot be reached')
M,I=jump(2.6,days=40); print('  ',[(closed(f(M,I,coins=.10)),round(f(M,I,coins=.10)[-1,0],3),'short',round(float(f(M,I,coins=.10)[-1,7]),3)) for f in(old,new)])
# room on real prices and the largest rises there
base.calendar(base.RD); p=base.REAL.p; H=base.REAL.H
print('7. real prices July 2015 to June 2025: largest rise to an hourly high within',{h:round(float(max(H[i:i+h].max()/p[i] for i in range(0,len(H)-h))),2) for h in(1,24,47,96,120)})
