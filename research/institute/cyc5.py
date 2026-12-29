from rules5 import C1,R1,L9
FAST=dict(macd=1,mdiv=1.5,msp=((4,12),(8,24),(16,48)))
S=(.03,.045,.06)
J={'gb':dict(gb=.045),'ggent':dict(ggent=1),'gsets45':dict(gsets=1,gbs=S),'sets':dict(sets=L9),'J1':dict(sets=L9,gsets=1,gbs=S),'J2':dict(sets=L9,gsets=1,gbs=S,clip=3.),'J3':dict(sets=L9,gsets=1,gbs=S,clip=3.,ggent=1),'J4':dict(gb=.045,clip=3.),
 'macdF':FAST,'macdD':dict(macd=1,mdiv=1.5),'portD':dict(port=1,top=1.),'corr200':dict(corr=.25,c200=1),'gb6':dict(gb=.06),'gb3':dict(gb=.03),'setsclip':dict(sets=L9,clip=3.)}
SETS={'c1':C1|R1,'c2':{'E1':{}}|J|R1}
D=dict(port=1,top=1.)
SETS['c3']={'E1':{}}|{'J1':J['J1'],'J2':J['J2'],'portD':D,'pFast':D|dict(phl=10),'pSlow':D|dict(phl=40),'pHigh':D|dict(pline=1.25,plow=.5),'J1D':J['J1']|D,'J1H':J['J1']|D|dict(pline=1.25,plow=.5),'setsH':dict(sets=L9)|D|dict(pline=1.25,plow=.5)}|R1
SETS['exam']={'E1':{}}|{k:J[k] for k in('J1','J2','gb')}|{'portD':D,'half':dict(k=.5)}|{f'J1k{z}':J['J1']|dict(k=z/100) for z in(85,70,55,40,20,10)}|R1
SETS['nine']={'E1':{}}|{f'{h}/{m}/{int(100*b)}':dict(hl=h,m=m,brake=b) for h,m,b in L9}|{f'L{L}':dict(looks=(L,)) for L in(20,25,30,35,40)}
SETS['adv']={'E1':{}}|{k:J[k] for k in('J1','J2')}|{'portD':D}|R1
SETS['why']={'E1':{}}|{k:J[k] for k in('sets','gsets45')}|{'J1':J['J1']}|R1
